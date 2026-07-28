-- Permit status query — schema
-- Creates the single `permits` table the counter staff query in plain English.

CREATE TABLE IF NOT EXISTS permits (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    permit_number       VARCHAR(32)  NOT NULL UNIQUE,
    permit_type         ENUM('Electrical','Plumbing','Mechanical','Building',
                             'Roofing','Solar','Demolition','Grading') NOT NULL,
    status              ENUM('Pending','Under Review','Approved','Issued',
                             'Rejected','Expired','Withdrawn') NOT NULL DEFAULT 'Pending',
    applicant_name      VARCHAR(120) NOT NULL,
    contractor_name     VARCHAR(120),
    property_address    VARCHAR(200) NOT NULL,
    parcel_number       VARCHAR(40),
    description         TEXT,
    submitted_date      DATE         NOT NULL,
    issued_date         DATE,
    expiration_date     DATE,
    fee                 DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    inspection_required TINYINT(1)   NOT NULL DEFAULT 0,
    created_at          TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,

    INDEX idx_permit_type (permit_type),
    INDEX idx_status (status),
    INDEX idx_submitted_date (submitted_date),
    INDEX idx_contractor (contractor_name)
);
