CREATE DATABASE IF NOT EXISTS blotterdb;
USE blotterdb;

CREATE TABLE `blotter_records` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `incident_type` VARCHAR(100) NOT NULL,
  `location` VARCHAR(255) NOT NULL,
  `date` DATE NOT NULL,
  `time` TIME NOT NULL,
  `description` TEXT,
  PRIMARY KEY (`id`)
);

INSERT INTO blotter_records (incident_type, location, date, time, description) VALUES
('Theft', 'Market Area', '2025-01-02', '09:30', 'Pickpocketing incident'),
('Assault', 'Barangay Hall', '2025-01-05', '21:15', 'Physical altercation'),
('Vandalism', 'Plaza', '2025-01-03', '02:00', 'Broken public property');
