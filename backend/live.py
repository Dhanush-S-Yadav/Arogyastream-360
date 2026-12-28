"""Single-process, synthetic hospital operations feed for the local dashboard."""
import asyncio
import json
import random
from collections import deque
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from fastapi.responses import StreamingResponse

DIRECTORY = json.loads((Path(__file__).parents[1] / "frontend/sites.json").read_text())


def now():
    return datetime.now(timezone.utc).isoformat()


class Simulation:
    def __init__(self, seed=None):
        self.rng = random.Random(seed)
        self.session = uuid4().hex
        self.started = now()
        self.seq = 0
        self.sites = []
        self.events = deque(maxlen=200)
        for i, site in enumerate(DIRECTORY):
            initial = 22 + (i * 13) % 27
            self.sites.append(dict(**site, capacity=50, opening=initial, occupied=initial,
                                   admissions=0, discharges=0, labs=0, readings=0, events=0))
        self.order = list(range(len(self.sites)))
        self.rng.shuffle(self.order)

    def tick(self):
        timestamp = now()
        for _ in range(4):
            index = self.seq % len(self.order)
            if not index:
                self.rng.shuffle(self.order)
            row = self.sites[self.order[index]]
            kind = self.rng.choice(["ICU reading", "Lab result", "Bed movement", "Bed movement"])
            if kind == "Bed movement":
                if row["occupied"] == 0 or self.rng.random() < (row["capacity"]-row["occupied"])/20:
                    kind = "Admission"
                    row["occupied"] += 1
                    row["admissions"] += 1
                else:
                    kind = "Discharge"
                    row["occupied"] -= 1
                    row["discharges"] += 1
                detail = f'{row["capacity"]-row["occupied"]} beds free'
            elif kind == "Lab result":
                row["labs"] += 1
                detail = f'{self.rng.randint(20,120)} min to result'
            else:
                row["readings"] += 1
                detail = f'Monitor {self.rng.randint(1,12):02d} reported'
            self.seq += 1
            row["events"] += 1
            self.events.appendleft(dict(seq=self.seq, at=timestamp, hospital=row["id"], kind=kind, detail=detail))

    def snapshot(self):
        return dict(session=self.session, started=self.started, seq=self.seq,
                    sites=[r.copy() for r in self.sites], events=list(self.events))


class LiveFeed:
    def __init__(self):
        self.sim = Simulation()
        self.changed = asyncio.Condition()
        self.sim.tick()

    async def run(self):
        while True:
            await asyncio.sleep(1)
            async with self.changed:
                self.sim.tick()
                self.changed.notify_all()

    def stream(self, hospital=None):
        async def generate():
            last = -1
            while True:
                async with self.changed:
                    await self.changed.wait_for(lambda: self.sim.seq != last)
                    frame = self.sim.snapshot()
                last = frame["seq"]
                frame["events"] = [e for e in frame["events"] if not hospital or e["hospital"] == hospital][:15]
                yield f"id: {last}\ndata: {json.dumps(frame)}\n\n"

        return StreamingResponse(generate(), media_type="text/event-stream",
                                 headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"})
