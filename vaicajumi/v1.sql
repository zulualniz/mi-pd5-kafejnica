-- V1: visi pieejamie ēdieni (ēdienkarte).
SELECT nosaukums, kategorija, cena_centi  -- kuras kolonnas rādīt
FROM edieni                               -- no tabulas ar ēdieniem
WHERE pieejams = 1                        -- tikai tos, ko šobrīd var pasūtīt
ORDER BY kategorija,                      -- vispirms sakārto pēc kategorijas (deserts, dzēriens, ēdiens)
         cena_centi ASC;                  -- kategorijas iekšienē – no lētākā uz dārgāko
