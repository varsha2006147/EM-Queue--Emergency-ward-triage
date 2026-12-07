-- EM-Queue schema (MySQL 8 / MariaDB 10.5+)
-- Applied automatically on API startup; safe to run repeatedly.

CREATE TABLE IF NOT EXISTS patients (
    id                  INT PRIMARY KEY,
    name                VARCHAR(100) NOT NULL,
    severity            TINYINT      NOT NULL,
    arrived_at          INT          NOT NULL,
    status              VARCHAR(20)  NOT NULL,
    treatment_remaining INT          NOT NULL,
    assigned_at         INT          NULL,      -- wait ends here (doctor + bed assigned)
    discharged_at       INT          NULL,
    CONSTRAINT chk_severity CHECK (severity BETWEEN 1 AND 5),
    INDEX idx_patients_status (status)
);

CREATE TABLE IF NOT EXISTS doctors (
    id                 INT PRIMARY KEY,
    name               VARCHAR(100) NOT NULL,
    busy               BOOLEAN      NOT NULL DEFAULT FALSE,
    current_patient_id INT NULL
);

CREATE TABLE IF NOT EXISTS beds (
    id                 INT PRIMARY KEY,
    occupied           BOOLEAN NOT NULL DEFAULT FALSE,
    current_patient_id INT NULL
);

CREATE TABLE IF NOT EXISTS events (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    timestamp  INT          NOT NULL,
    event_type VARCHAR(20)  NOT NULL,
    patient_id INT          NOT NULL,
    details    VARCHAR(255) NOT NULL DEFAULT '',
    FOREIGN KEY (patient_id) REFERENCES patients(id),
    INDEX idx_events_patient (patient_id)
);

-- Single-row table holding the simulator clock. The wait-time columns are kept for
-- compatibility; metrics are now derived from patients.assigned_at - arrived_at.
CREATE TABLE IF NOT EXISTS sim_state (
    id                 TINYINT PRIMARY KEY,
    current_time_min   INT    NOT NULL,
    total_wait_minutes DOUBLE NOT NULL,
    max_wait_minutes   DOUBLE NOT NULL,
    served_count       INT    NOT NULL
);
