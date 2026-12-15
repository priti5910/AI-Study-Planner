
CREATE DATABASE study_planner;
USE study_planner;
DROP TABLE IF EXISTS study_records;

CREATE TABLE study_records (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    test_date   DATE NOT NULL,
    subject     VARCHAR(30) NOT NULL,
    topic       VARCHAR(50) NOT NULL,
    score       INT NOT NULL,
    max_marks   INT NOT NULL,
    study_hours DECIMAL(4,1) NOT NULL   -- hours spent on this topic
);

INSERT INTO study_records (test_date, subject, topic, score, max_marks, study_hours) VALUES
('2026-11-02','Excel','Formulas',45,50,2),
('2026-11-09','Excel','Sorting and filters',47,50,1),
('2026-11-16','Excel','VLOOKUP',40,50,3),
('2026-11-23','Excel','Pivot tables',42,50,3),
('2026-11-03','SQL','SELECT and WHERE',46,50,2),
('2026-11-10','SQL','GROUP BY',41,50,3),
('2026-11-17','SQL','Joins',32,50,5),
('2026-11-24','SQL','Window functions',25,50,5),
('2026-11-04','Python','Variables and data types',44,50,2),
('2026-11-11','Python','Loops',40,50,3),
('2026-11-18','Python','Functions',34,50,4),
('2026-11-25','Python','Pandas',28,50,5),
('2026-11-05','Power BI','Data loading',40,50,2),
('2026-11-12','Power BI','Data modelling',30,50,4),
('2026-11-19','Power BI','DAX',22,50,5),
('2026-11-26','Power BI','Dashboard design',38,50,4),
('2026-11-06','Statistics','Mean and median',38,50,2),
('2026-11-13','Statistics','Standard deviation',29,50,3),
('2026-11-20','Statistics','Probability',21,50,3),
('2026-11-27','Statistics','Hypothesis testing',18,50,4);

select * from study_records;

-- Which subject is weakest?
SELECT subject,
       ROUND(SUM(score) * 100 / SUM(max_marks), 1) AS avg_percent,
       SUM(study_hours) AS total_hours
FROM study_records
GROUP BY subject
ORDER BY avg_percent;

-- Which topics need revision first?
SELECT subject, topic, ROUND(score * 100 / max_marks, 1) AS percent
FROM study_records
ORDER BY percent
LIMIT 5;

--  Topics below 60% (should give 6 rows)
SELECT subject, topic, score * 100 / max_marks AS percent
FROM study_records
WHERE score * 100 / max_marks < 60;

-- Label each topic
SELECT subject, topic,
       CASE
           WHEN score * 100 / max_marks >= 80 THEN 'Strong'
           WHEN score * 100 / max_marks >= 60 THEN 'Average'
           ELSE 'Revise'
       END AS status
FROM study_records;

-- Weakest topic in each subject
SELECT subject, topic, score
FROM (
    SELECT subject, topic, score,
           RANK() OVER (PARTITION BY subject ORDER BY score * 1.0 / max_marks) AS rnk
    FROM study_records
) AS ranked
WHERE rnk = 1;

-- Suppose you revise Hypothesis testing and take the test again:
INSERT INTO study_records (test_date, subject, topic, score, max_marks, study_hours)
VALUES ('2026-12-01', 'Statistics', 'Hypothesis testing', 32, 50, 3);

-- See your improvement:
SELECT test_date, score, study_hours
FROM study_records
WHERE topic = 'Hypothesis testing'
ORDER BY test_date;


