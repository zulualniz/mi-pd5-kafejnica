-- V3: trīs visvairāk pārdotie ēdieni.
SELECT e.nosaukums,                     -- ēdiena nosaukums
       SUM(r.daudzums) AS pardots       -- cik gabalu kopā pārdots visos pasūtījumos
FROM pasutijuma_rindas AS r             -- ņem visas pasūtījumu rindas (saīsināti "r")
JOIN edieni AS e                        -- un pievieno ēdienu tabulu (saīsināti "e")
  ON e.id = r.ediena_id                 -- lai pēc ediena_id uzzinātu ēdiena nosaukumu
GROUP BY e.id, e.nosaukums              -- saskaita atsevišķi katram ēdienam
ORDER BY pardots DESC,                  -- vispirms visvairāk pārdotie
         e.nosaukums                    -- ja pārdots vienādi – pēc nosaukuma alfabētiski
LIMIT 3;                                -- rāda tikai pirmos trīs
