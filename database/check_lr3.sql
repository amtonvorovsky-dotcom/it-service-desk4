SELECT VERSION(), DATABASE(), CURRENT_USER();
SHOW TABLES;
SELECT COUNT(*) AS total FROM tickets;
SELECT t.id, t.title, e.name FROM tickets t
JOIN equipment e ON e.id=t.equipment_id ORDER BY t.id;
SELECT status, COUNT(*) AS n FROM tickets GROUP BY status;
SELECT (SELECT COUNT(*) FROM tickets) AS tickets,
       (SELECT COUNT(*) FROM ticket_events) AS events;
