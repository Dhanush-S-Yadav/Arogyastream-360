SELECT hospital,COUNT(*) AS records,AVG("value") AS mean FROM icu GROUP BY hospital ORDER BY hospital
