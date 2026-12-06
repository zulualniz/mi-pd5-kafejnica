-- V2: katra pasūtījuma kopsumma centos.
SELECT p.id,                                             -- pasūtījuma numurs
       p.klients,                                        -- kurš pasūtīja
       SUM(r.daudzums * r.cena_centi) AS kopsumma_centi  -- katrai rindai daudzums × cena, tad visu saskaita
FROM pasutijumi AS p                                     -- ņem pasūtījumus (saīsināti "p")
JOIN pasutijuma_rindas AS r                              -- un pievieno to rindas (saīsināti "r")
  ON r.pasutijuma_id = p.id                              -- rinda pieder pasūtījumam, ja numuri sakrīt
GROUP BY p.id, p.klients                                 -- saskaita atsevišķi katram pasūtījumam
ORDER BY p.id;                                           -- sakārto pēc pasūtījuma numura
