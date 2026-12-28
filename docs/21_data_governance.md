# data governance

Treat Bronze, landing, audit details, token key and quarantine as restricted. Silver is pseudonymous. The patient label becomes *** and patient IDs use a local random salt. Protect the salt separately in production and use managed keyed tokens. Grant operators aggregate views only. The synthetic simulator is local and unauthenticated. Do not expose it to a network. Define retention with legal owners before any real deployment. No regulatory compliance claim is made.
