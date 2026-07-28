-- Permit status query — sample data
-- Realistic county building-permit applications spanning several months, types and statuses.
-- Includes multiple Electrical permits still Pending from June so the flagship
-- question ("How many electrical permits are still pending from June?") returns a real answer.

INSERT INTO permits
    (permit_number, permit_type, status, applicant_name, contractor_name,
     property_address, parcel_number, description,
     submitted_date, issued_date, expiration_date, fee, inspection_required)
VALUES
-- ---- Electrical, Pending, June 2025 (the flagship set) ------------------------
('ELE-2025-0101','Electrical','Pending','Maria Alvarez','Bright Spark Electric',
 '482 Cedar Ln','014-221-008','Service panel upgrade to 200A','2025-06-03',NULL,NULL,185.00,1),
('ELE-2025-0102','Electrical','Pending','James Whitfield','Voltmaster LLC',
 '77 Birch St','014-118-042','New circuit for garage workshop','2025-06-11',NULL,NULL,120.00,1),
('ELE-2025-0103','Electrical','Pending','Priya Nair','Bright Spark Electric',
 '1290 Maple Ave','018-902-114','EV charger installation','2025-06-18',NULL,NULL,150.00,1),
('ELE-2025-0104','Electrical','Pending','Derek Osei','Current Solutions',
 '55 Willow Ct','014-330-077','Rewire of detached ADU','2025-06-24',NULL,NULL,240.00,1),
('ELE-2025-0105','Electrical','Pending','Susan Choi','Voltmaster LLC',
 '903 Elm Dr','021-455-019','Sub-panel for pool equipment','2025-06-28',NULL,NULL,175.00,1),

-- ---- Electrical, other statuses / months -------------------------------------
('ELE-2025-0088','Electrical','Issued','Robert Klein','Current Solutions',
 '12 Oak Terrace','014-221-100','Whole-house rewire','2025-05-12','2025-05-30','2026-05-30',310.00,1),
('ELE-2025-0090','Electrical','Approved','Nina Petrova','Bright Spark Electric',
 '640 Pine St','018-100-055','Generator interlock kit','2025-05-22','2025-06-05','2026-06-05',95.00,1),
('ELE-2025-0130','Electrical','Under Review','Tomas Reyes','Voltmaster LLC',
 '210 Aspen Way','021-455-200','Commercial lighting retrofit','2025-07-02',NULL,NULL,430.00,1),
('ELE-2025-0140','Electrical','Rejected','Grace Liu','Homeowner',
 '18 Spruce Rd','014-118-300','DIY panel move — incomplete plans','2025-07-09',NULL,NULL,60.00,0),

-- ---- Plumbing ----------------------------------------------------------------
('PLM-2025-0201','Plumbing','Approved','Angela Ford','Reliable Plumbing Co',
 '341 Cedar Ln','014-221-050','Sewer lateral replacement','2025-05-18','2025-06-01','2026-06-01',220.00,1),
('PLM-2025-0202','Plumbing','Approved','Hassan Ali','AquaFlow Services',
 '88 Birch St','014-118-090','Water heater replacement','2025-06-06','2025-06-20','2026-06-20',110.00,1),
('PLM-2025-0203','Plumbing','Issued','Emily Carter','Reliable Plumbing Co',
 '1502 Maple Ave','018-902-220','Repipe copper to PEX','2025-06-14','2025-06-29','2026-06-29',265.00,1),
('PLM-2025-0204','Plumbing','Pending','Marcus Bell','AquaFlow Services',
 '47 Willow Ct','014-330-140','Backflow preventer install','2025-06-25',NULL,NULL,130.00,1),
('PLM-2025-0205','Plumbing','Under Review','Sofia Marin','Reliable Plumbing Co',
 '712 Elm Dr','021-455-260','Gas line extension','2025-07-05',NULL,NULL,180.00,1),
('PLM-2025-0206','Plumbing','Withdrawn','Kevin Doyle','Homeowner',
 '9 Spruce Rd','014-118-330','Bathroom rough-in — cancelled','2025-06-30',NULL,NULL,90.00,0),

-- ---- Building ----------------------------------------------------------------
('BLD-2025-0301','Building','Issued','Laura Simmons','Keystone Builders',
 '25 Oak Terrace','014-221-160','Single-story rear addition','2025-04-10','2025-05-15','2026-11-15',1450.00,1),
('BLD-2025-0302','Building','Approved','Daniel Wong','Summit Construction',
 '133 Pine St','018-100-120','Detached ADU 640 sqft','2025-05-28','2025-06-25','2026-12-25',1980.00,1),
('BLD-2025-0303','Building','Under Review','Rachel Green','Keystone Builders',
 '400 Aspen Way','021-455-320','Two-story addition','2025-06-16',NULL,NULL,2450.00,1),
('BLD-2025-0304','Building','Pending','Omar Farouk','Summit Construction',
 '61 Cedar Ln','014-221-190','Garage conversion to living space','2025-06-27',NULL,NULL,890.00,1),
('BLD-2025-0305','Building','Issued','Helen Park','Meridian Homes',
 '2201 Maple Ave','018-902-360','New SFR 2,200 sqft','2025-03-05','2025-04-20','2026-10-20',5200.00,1),
('BLD-2025-0306','Building','Expired','Victor Ramos','Summit Construction',
 '5 Spruce Rd','014-118-400','Deck expansion — permit lapsed','2024-08-14','2024-09-01','2025-03-01',260.00,1),

-- ---- Mechanical --------------------------------------------------------------
('MEC-2025-0401','Mechanical','Issued','Ivan Petrov','Comfort Air HVAC',
 '18 Oak Terrace','014-221-210','Central AC replacement','2025-06-02','2025-06-16','2026-06-16',175.00,1),
('MEC-2025-0402','Mechanical','Approved','Wendy Tran','Comfort Air HVAC',
 '256 Pine St','018-100-180','Furnace replacement','2025-06-19','2025-07-01','2026-07-01',160.00,1),
('MEC-2025-0403','Mechanical','Pending','Carlos Mendez','Peak Mechanical',
 '77 Aspen Way','021-455-380','Mini-split system, 3 zones','2025-07-08',NULL,NULL,210.00,1),
('MEC-2025-0404','Mechanical','Under Review','Aisha Khan','Peak Mechanical',
 '340 Cedar Ln','014-221-240','Commercial rooftop unit','2025-07-14',NULL,NULL,520.00,1),

-- ---- Roofing -----------------------------------------------------------------
('ROF-2025-0501','Roofing','Issued','Peter Novak','Apex Roofing',
 '92 Birch St','014-118-450','Comp shingle re-roof','2025-05-09','2025-05-22','2026-05-22',140.00,0),
('ROF-2025-0502','Roofing','Approved','Diana Cruz','Apex Roofing',
 '1188 Maple Ave','018-902-480','Tile roof repair','2025-06-12','2025-06-26','2026-06-26',120.00,0),
('ROF-2025-0503','Roofing','Pending','Frank Turner','Summit Roofing',
 '63 Willow Ct','014-330-260','Full re-roof after storm','2025-06-29',NULL,NULL,155.00,0),

-- ---- Solar -------------------------------------------------------------------
('SOL-2025-0601','Solar','Issued','Grace Kim','SunHarvest Solar',
 '500 Pine St','018-100-240','8.4 kW rooftop PV','2025-05-15','2025-06-02','2026-06-02',95.00,1),
('SOL-2025-0602','Solar','Under Review','Leo Barnes','SunHarvest Solar',
 '820 Aspen Way','021-455-440','PV + battery storage','2025-06-21',NULL,NULL,145.00,1),
('SOL-2025-0603','Solar','Pending','Mei Wong','GreenRay Energy',
 '44 Cedar Ln','014-221-270','Ground-mount array','2025-07-03',NULL,NULL,180.00,1),

-- ---- Demolition & Grading ----------------------------------------------------
('DEM-2025-0701','Demolition','Approved','Hugo Silva','Tearline Demo',
 '7 Spruce Rd','014-118-500','Demolish detached garage','2025-06-09','2025-06-23','2025-12-23',300.00,1),
('DEM-2025-0702','Demolition','Pending','Olivia Stone','Tearline Demo',
 '150 Oak Terrace','014-221-300','Interior demo for remodel','2025-07-11',NULL,NULL,250.00,1),
('GRD-2025-0801','Grading','Under Review','Sam Porter','Earthworks Inc',
 '990 Aspen Way','021-455-500','Site grading for new SFR','2025-06-17',NULL,NULL,420.00,1),
('GRD-2025-0802','Grading','Issued','Nadia Rahman','Earthworks Inc',
 '31 Cedar Ln','014-221-330','Driveway cut and fill','2025-05-26','2025-06-10','2026-06-10',360.00,1),

-- ---- A few older / expired records for date-range questions -------------------
('BLD-2024-0290','Building','Expired','Paul Green','Legacy Builders',
 '14 Birch St','014-118-600','Room addition — expired','2024-06-04','2024-07-01','2025-01-01',700.00,1),
('ELE-2024-0075','Electrical','Issued','Tina Wells','Voltmaster LLC',
 '221 Pine St','018-100-320','Panel upgrade','2024-06-20','2024-07-05','2025-07-05',180.00,1),
('PLM-2024-0180','Plumbing','Issued','George Hart','AquaFlow Services',
 '60 Willow Ct','014-330-400','Sewer repair','2024-06-28','2024-07-12','2025-07-12',210.00,1);
