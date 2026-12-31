# Data dictionary

Generated from `telecom_database.sql` by `parse_ddl.py`; do not edit by hand. All rows in the dump are fictional. AI-assisted.

12 tables. 1 without a primary key. 11 foreign keys.

## billing

Primary key: BillID

| Column | Type | Nullable | Key |
| --- | --- | --- | --- |
| `BillID` | int | no | PK |
| `CustomerID` | int | yes | FK to customer.CustomerID |
| `BillingDate` | date | yes |  |
| `TotalAmount` | decimal(10,2) | yes |  |

## customer

Primary key: CustomerID

| Column | Type | Nullable | Key |
| --- | --- | --- | --- |
| `CustomerID` | int | no | PK |
| `Name` | varchar(50) | yes |  |
| `Email` | varchar(100) | yes |  |
| `PhoneNumber` | varchar(20) | yes |  |
| `Address` | varchar(255) | yes |  |

## customersupport

Primary key: CaseID

| Column | Type | Nullable | Key |
| --- | --- | --- | --- |
| `CaseID` | int | no | PK |
| `CustomerID` | int | yes | FK to customer.CustomerID |
| `IssueDescription` | text | yes |  |
| `Status` | varchar(20) | yes |  |
| `DateOpened` | date | yes |  |

## network

Primary key: NetworkID

| Column | Type | Nullable | Key |
| --- | --- | --- | --- |
| `NetworkID` | int | no | PK |
| `NetworkName` | varchar(50) | yes |  |
| `TechnologyType` | varchar(20) | yes |  |

## networkperformance

Primary key: NetworkID, LogTimestamp

| Column | Type | Nullable | Key |
| --- | --- | --- | --- |
| `NetworkID` | int | no | PK; FK to network.NetworkID |
| `LogTimestamp` | datetime | no | PK |
| `AvailabilityPercent` | decimal(5,2) | yes |  |
| `AvgLatency` | decimal(5,2) | yes |  |

## networktower

Primary key: TowerID

| Column | Type | Nullable | Key |
| --- | --- | --- | --- |
| `TowerID` | int | no | PK |
| `NetworkID` | int | yes | FK to network.NetworkID |
| `Location` | varchar(100) | yes |  |
| `Status` | varchar(20) | yes |  |

## satisfactionsurvey

Primary key: CustomerID, SurveyDate

| Column | Type | Nullable | Key |
| --- | --- | --- | --- |
| `CustomerID` | int | no | PK; FK to customer.CustomerID |
| `SurveyDate` | date | no | PK |
| `SatisfactionRating` | int | yes |  |
| `Remarks` | text | yes |  |

## serviceplan

Primary key: PlanID

| Column | Type | Nullable | Key |
| --- | --- | --- | --- |
| `PlanID` | int | no | PK |
| `PlanName` | varchar(100) | yes |  |
| `Type` | varchar(20) | yes |  |
| `Cost` | decimal(10,2) | yes |  |
| `Validity` | int | yes |  |

## serviceplanreview

Primary key: CustomerID, PlanID, ReviewDate

| Column | Type | Nullable | Key |
| --- | --- | --- | --- |
| `CustomerID` | int | no | PK; FK to customer.CustomerID |
| `PlanID` | int | no | PK; FK to serviceplan.PlanID |
| `ReviewDate` | date | no | PK |
| `Rating` | int | yes |  |
| `Review` | text | yes |  |

## supportfeedback

Primary key: none declared

| Column | Type | Nullable | Key |
| --- | --- | --- | --- |
| `CaseID` | int | no | FK to customersupport.CaseID |
| `Rating` | int | yes |  |
| `Comment` | text | yes |  |

## towerperformancelog

Primary key: TowerID, LogTimestamp

| Column | Type | Nullable | Key |
| --- | --- | --- | --- |
| `TowerID` | int | no | PK; FK to networktower.TowerID |
| `LogTimestamp` | datetime | no | PK |
| `SignalStrength` | decimal(5,2) | yes |  |

## usagerecord

Primary key: UsageID

| Column | Type | Nullable | Key |
| --- | --- | --- | --- |
| `UsageID` | int | no | PK |
| `CustomerID` | int | yes | FK to customer.CustomerID |
| `NetworkID` | int | yes | FK to network.NetworkID |
| `UsageType` | varchar(20) | yes |  |
