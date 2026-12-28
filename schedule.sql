SELECT tech, hour, name AS customer
FROM schedule JOIN customers ON customers.id = schedule.customer
WHERE day = CURRENT_DATE + 1 ORDER BY tech, hour;
