-- ================================================================
-- Frontier Insurance - Azure SQL Database Schema
-- ================================================================
-- This schema supports the complete AI-Agent Native insurance platform
-- Designed for Azure SQL Database with support for JSON, temporal tables,
-- and advanced indexing for optimal performance.
-- ================================================================

-- ================================================================
-- DROP TABLES (for clean re-deployment)
-- ================================================================

IF OBJECT_ID('dbo.WorkflowStep', 'U') IS NOT NULL DROP TABLE dbo.WorkflowStep;
IF OBJECT_ID('dbo.WorkflowExecution', 'U') IS NOT NULL DROP TABLE dbo.WorkflowExecution;
IF OBJECT_ID('dbo.Event', 'U') IS NOT NULL DROP TABLE dbo.Event;
IF OBJECT_ID('dbo.Document', 'U') IS NOT NULL DROP TABLE dbo.Document;
IF OBJECT_ID('dbo.Interaction', 'U') IS NOT NULL DROP TABLE dbo.Interaction;
IF OBJECT_ID('dbo.PremiumTransaction', 'U') IS NOT NULL DROP TABLE dbo.PremiumTransaction;
IF OBJECT_ID('dbo.Claim', 'U') IS NOT NULL DROP TABLE dbo.Claim;
IF OBJECT_ID('dbo.Policy', 'U') IS NOT NULL DROP TABLE dbo.Policy;
IF OBJECT_ID('dbo.Product', 'U') IS NOT NULL DROP TABLE dbo.Product;
IF OBJECT_ID('dbo.Agent', 'U') IS NOT NULL DROP TABLE dbo.Agent;
IF OBJECT_ID('dbo.Customer', 'U') IS NOT NULL DROP TABLE dbo.Customer;

-- ================================================================
-- CORE TABLES
-- ================================================================

-- ----------------------------------------------------------------
-- Customer (Policyholder)
-- ----------------------------------------------------------------
CREATE TABLE dbo.Customer (
    customer_id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
    first_name NVARCHAR(100) NOT NULL,
    last_name NVARCHAR(100) NOT NULL,
    date_of_birth DATE,
    email NVARCHAR(255) NOT NULL,
    phone NVARCHAR(20),
    
    -- Address stored as JSON for flexibility
    address NVARCHAR(MAX) CHECK (ISJSON(address) = 1),
    
    credit_score INT CHECK (credit_score BETWEEN 300 AND 850),
    occupation NVARCHAR(100),
    marital_status NVARCHAR(20) CHECK (marital_status IN ('Single', 'Married', 'Divorced', 'Widowed')),
    risk_profile NVARCHAR(20) CHECK (risk_profile IN ('Preferred', 'Standard', 'Substandard')),
    customer_since DATE NOT NULL DEFAULT GETDATE(),
    status NVARCHAR(20) NOT NULL DEFAULT 'Active' CHECK (status IN ('Active', 'Inactive', 'Suspended')),
    
    -- Audit fields
    created_at DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME(),
    updated_at DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME(),
    created_by NVARCHAR(100),
    updated_by NVARCHAR(100),
    
    -- Indexes
    INDEX IX_Customer_Email UNIQUE (email),
    INDEX IX_Customer_Name (last_name, first_name),
    INDEX IX_Customer_Status (status) WHERE status = 'Active'
);

-- ----------------------------------------------------------------
-- Agent (AI Agent, Human Agent, or Broker)
-- ----------------------------------------------------------------
CREATE TABLE dbo.Agent (
    agent_id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
    agent_type NVARCHAR(20) NOT NULL CHECK (agent_type IN ('AI_Agent', 'Human_Agent', 'Broker', 'System')),
    agent_name NVARCHAR(100) NOT NULL,
    agent_role NVARCHAR(50) NOT NULL CHECK (agent_role IN ('Quote', 'Underwriting', 'Claims', 'Fraud', 'Pricing', 'Service', 'Admin', 'Policy')),
    specialization NVARCHAR(100),
    
    -- JSON fields for flexible data
    capabilities NVARCHAR(MAX) CHECK (ISJSON(capabilities) = 1),
    performance_metrics NVARCHAR(MAX) CHECK (ISJSON(performance_metrics) = 1),
    
    is_active BIT NOT NULL DEFAULT 1,
    assigned_region NVARCHAR(100),
    license_number NVARCHAR(50),
    
    created_at DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME(),
    updated_at DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME(),
    
    INDEX IX_Agent_Type_Role (agent_type, agent_role),
    INDEX IX_Agent_Active (is_active) WHERE is_active = 1
);

-- ----------------------------------------------------------------
-- Product
-- ----------------------------------------------------------------
CREATE TABLE dbo.Product (
    product_id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
    product_code NVARCHAR(50) NOT NULL UNIQUE,
    product_name NVARCHAR(200) NOT NULL,
    category NVARCHAR(50) NOT NULL CHECK (category IN ('Auto', 'Home', 'Life', 'Health', 'Commercial')),
    description NVARCHAR(MAX),
    base_premium_rate DECIMAL(10, 2) NOT NULL,
    
    -- JSON fields
    coverage_limits NVARCHAR(MAX) CHECK (ISJSON(coverage_limits) = 1),
    available_deductibles NVARCHAR(MAX) CHECK (ISJSON(available_deductibles) = 1),
    available_discounts NVARCHAR(MAX) CHECK (ISJSON(available_discounts) = 1),
    underwriting_rules NVARCHAR(MAX) CHECK (ISJSON(underwriting_rules) = 1),
    pricing_factors NVARCHAR(MAX) CHECK (ISJSON(pricing_factors) = 1),
    
    is_active BIT NOT NULL DEFAULT 1,
    effective_date DATE NOT NULL,
    retirement_date DATE,
    
    created_at DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME(),
    updated_at DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME(),
    
    INDEX IX_Product_Category (category) WHERE is_active = 1,
    INDEX IX_Product_Code (product_code)
);

-- ----------------------------------------------------------------
-- Policy
-- ----------------------------------------------------------------
CREATE TABLE dbo.Policy (
    policy_id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
    policy_number AS ('POL-' + CAST(YEAR(created_at) AS VARCHAR(4)) + '-' + RIGHT('000000' + CAST(policy_id AS VARCHAR(36)), 6)) PERSISTED,
    
    customer_id UNIQUEIDENTIFIER NOT NULL,
    product_id UNIQUEIDENTIFIER NOT NULL,
    agent_id UNIQUEIDENTIFIER,
    
    coverage_type NVARCHAR(50) NOT NULL,
    coverage_amount DECIMAL(15, 2) NOT NULL,
    deductible DECIMAL(10, 2) NOT NULL,
    annual_premium DECIMAL(10, 2) NOT NULL,
    monthly_premium DECIMAL(10, 2) NOT NULL,
    payment_frequency NVARCHAR(20) CHECK (payment_frequency IN ('Annual', 'Semi-Annual', 'Quarterly', 'Monthly')),
    
    effective_date DATE NOT NULL,
    expiration_date DATE NOT NULL,
    status NVARCHAR(20) NOT NULL DEFAULT 'Quote' CHECK (status IN ('Quote', 'Pending', 'Active', 'Lapsed', 'Cancelled', 'Expired')),
    
    risk_tier NVARCHAR(20) CHECK (risk_tier IN ('Low', 'Medium', 'High', 'Unacceptable')),
    underwriting_decision NVARCHAR(20) CHECK (underwriting_decision IN ('APPROVE', 'DECLINE', 'REFER')),
    fraud_score INT CHECK (fraud_score BETWEEN 0 AND 100),
    discount_percentage INT CHECK (discount_percentage BETWEEN 0 AND 100),
    
    -- JSON fields
    discounts_applied NVARCHAR(MAX) CHECK (ISJSON(discounts_applied) = 1),
    
    terms_conditions_url NVARCHAR(500),
    
    created_at DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME(),
    updated_at DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME(),
    created_by NVARCHAR(100),
    updated_by NVARCHAR(100),
    
    CONSTRAINT FK_Policy_Customer FOREIGN KEY (customer_id) REFERENCES dbo.Customer(customer_id),
    CONSTRAINT FK_Policy_Product FOREIGN KEY (product_id) REFERENCES dbo.Product(product_id),
    CONSTRAINT FK_Policy_Agent FOREIGN KEY (agent_id) REFERENCES dbo.Agent(agent_id),
    
    INDEX IX_Policy_Customer (customer_id),
    INDEX IX_Policy_Status (status),
    INDEX IX_Policy_Dates (effective_date, expiration_date),
    INDEX IX_Policy_Number UNIQUE (policy_number)
);

-- ----------------------------------------------------------------
-- Claim
-- ----------------------------------------------------------------
CREATE TABLE dbo.Claim (
    claim_id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
    claim_number AS ('CLM-' + CAST(YEAR(created_at) AS VARCHAR(4)) + '-' + RIGHT('000000' + CAST(claim_id AS VARCHAR(36)), 6)) PERSISTED,
    
    policy_id UNIQUEIDENTIFIER NOT NULL,
    customer_id UNIQUEIDENTIFIER NOT NULL, -- Denormalized for performance
    assigned_adjuster_id UNIQUEIDENTIFIER,
    
    claim_type NVARCHAR(50) NOT NULL,
    incident_date DATE NOT NULL,
    reported_date DATE NOT NULL DEFAULT CAST(GETDATE() AS DATE),
    claim_description NVARCHAR(MAX) NOT NULL,
    loss_location NVARCHAR(500),
    
    claimed_amount DECIMAL(15, 2) NOT NULL,
    estimated_amount DECIMAL(15, 2),
    reserved_amount DECIMAL(15, 2),
    settled_amount DECIMAL(15, 2) DEFAULT 0,
    deductible_applied DECIMAL(10, 2),
    
    status NVARCHAR(30) NOT NULL DEFAULT 'Reported' CHECK (status IN ('Reported', 'Registered', 'Investigating', 'Approved', 'Denied', 'Settled', 'Closed')),
    decision NVARCHAR(30) CHECK (decision IN ('APPROVE', 'PARTIAL_APPROVE', 'DENY', 'INVESTIGATE')),
    denial_reason NVARCHAR(MAX),
    
    fraud_score INT CHECK (fraud_score BETWEEN 0 AND 100),
    fraud_flags NVARCHAR(MAX) CHECK (ISJSON(fraud_flags) = 1),
    severity NVARCHAR(20) CHECK (severity IN ('Minor', 'Moderate', 'Major', 'Catastrophic')),
    routing NVARCHAR(30) CHECK (routing IN ('Fast Track', 'Standard', 'Complex', 'Fraud Review')),
    
    settlement_date DATE,
    payment_date DATE,
    payment_method NVARCHAR(20) CHECK (payment_method IN ('Check', 'ACH', 'Wire')),
    
    created_at DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME(),
    updated_at DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME(),
    created_by NVARCHAR(100),
    updated_by NVARCHAR(100),
    
    CONSTRAINT FK_Claim_Policy FOREIGN KEY (policy_id) REFERENCES dbo.Policy(policy_id),
    CONSTRAINT FK_Claim_Customer FOREIGN KEY (customer_id) REFERENCES dbo.Customer(customer_id),
    CONSTRAINT FK_Claim_Adjuster FOREIGN KEY (assigned_adjuster_id) REFERENCES dbo.Agent(agent_id),
    
    INDEX IX_Claim_Policy (policy_id),
    INDEX IX_Claim_Customer (customer_id),
    INDEX IX_Claim_Status (status),
    INDEX IX_Claim_Dates (incident_date, reported_date),
    INDEX IX_Claim_Number UNIQUE (claim_number)
);

-- ----------------------------------------------------------------
-- Premium Transaction
-- ----------------------------------------------------------------
CREATE TABLE dbo.PremiumTransaction (
    transaction_id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
    policy_id UNIQUEIDENTIFIER NOT NULL,
    customer_id UNIQUEIDENTIFIER NOT NULL,
    
    transaction_type NVARCHAR(20) NOT NULL CHECK (transaction_type IN ('Premium', 'Refund', 'Adjustment')),
    amount DECIMAL(10, 2) NOT NULL,
    payment_method NVARCHAR(30) CHECK (payment_method IN ('Credit Card', 'ACH', 'Check', 'Wire')),
    payment_status NVARCHAR(20) NOT NULL CHECK (payment_status IN ('Pending', 'Completed', 'Failed', 'Reversed')),
    
    due_date DATE NOT NULL,
    payment_date DATE,
    invoice_number NVARCHAR(50),
    billing_period_start DATE NOT NULL,
    billing_period_end DATE NOT NULL,
    
    created_at DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME(),
    processed_by NVARCHAR(100),
    
    CONSTRAINT FK_Transaction_Policy FOREIGN KEY (policy_id) REFERENCES dbo.Policy(policy_id),
    CONSTRAINT FK_Transaction_Customer FOREIGN KEY (customer_id) REFERENCES dbo.Customer(customer_id),
    
    INDEX IX_Transaction_Policy (policy_id),
    INDEX IX_Transaction_Customer (customer_id),
    INDEX IX_Transaction_Status (payment_status),
    INDEX IX_Transaction_Dates (due_date, payment_date)
);

-- ----------------------------------------------------------------
-- Interaction (Customer Service)
-- ----------------------------------------------------------------
CREATE TABLE dbo.Interaction (
    interaction_id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
    customer_id UNIQUEIDENTIFIER NOT NULL,
    handled_by_agent_id UNIQUEIDENTIFIER,
    
    interaction_type NVARCHAR(30) NOT NULL CHECK (interaction_type IN ('Call', 'Email', 'Chat', 'Portal', 'Copilot')),
    interaction_date DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME(),
    channel NVARCHAR(30) CHECK (channel IN ('Phone', 'Email', 'Web', 'Mobile', 'Copilot')),
    subject NVARCHAR(200),
    description NVARCHAR(MAX),
    
    resolution_status NVARCHAR(30) NOT NULL DEFAULT 'Open' CHECK (resolution_status IN ('Open', 'In Progress', 'Resolved', 'Escalated')),
    sentiment NVARCHAR(20) CHECK (sentiment IN ('Positive', 'Neutral', 'Negative')),
    satisfaction_score INT CHECK (satisfaction_score BETWEEN 1 AND 5),
    
    created_at DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME(),
    resolved_at DATETIME2,
    
    CONSTRAINT FK_Interaction_Customer FOREIGN KEY (customer_id) REFERENCES dbo.Customer(customer_id),
    CONSTRAINT FK_Interaction_Agent FOREIGN KEY (handled_by_agent_id) REFERENCES dbo.Agent(agent_id),
    
    INDEX IX_Interaction_Customer (customer_id),
    INDEX IX_Interaction_Date (interaction_date),
    INDEX IX_Interaction_Status (resolution_status)
);

-- ----------------------------------------------------------------
-- Document
-- ----------------------------------------------------------------
CREATE TABLE dbo.Document (
    document_id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
    document_type NVARCHAR(50) NOT NULL CHECK (document_type IN ('Application', 'Policy', 'Claim', 'Photo', 'Invoice', 'Correspondence')),
    document_name NVARCHAR(255) NOT NULL,
    document_url NVARCHAR(1000) NOT NULL,
    document_size BIGINT,
    mime_type NVARCHAR(100),
    
    related_entity_type NVARCHAR(50) CHECK (related_entity_type IN ('Customer', 'Policy', 'Claim')),
    related_entity_id UNIQUEIDENTIFIER,
    
    uploaded_by NVARCHAR(100),
    upload_date DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME(),
    is_verified BIT NOT NULL DEFAULT 0,
    
    metadata NVARCHAR(MAX) CHECK (ISJSON(metadata) = 1),
    
    INDEX IX_Document_Entity (related_entity_type, related_entity_id),
    INDEX IX_Document_Type (document_type),
    INDEX IX_Document_Date (upload_date)
);

-- ----------------------------------------------------------------
-- Event (Event Sourcing)
-- ----------------------------------------------------------------
CREATE TABLE dbo.Event (
    event_id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
    event_type NVARCHAR(100) NOT NULL,
    event_category NVARCHAR(50) NOT NULL CHECK (event_category IN ('Quote', 'Policy', 'Claim', 'Payment', 'Service', 'Risk', 'Compliance')),
    event_timestamp DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME(),
    
    aggregate_type NVARCHAR(50) NOT NULL CHECK (aggregate_type IN ('Customer', 'Policy', 'Claim', 'Payment')),
    aggregate_id UNIQUEIDENTIFIER NOT NULL,
    
    event_data NVARCHAR(MAX) NOT NULL CHECK (ISJSON(event_data) = 1),
    source_agent_id UNIQUEIDENTIFIER,
    
    correlation_id UNIQUEIDENTIFIER,
    causation_id UNIQUEIDENTIFIER,
    
    is_processed BIT NOT NULL DEFAULT 0,
    processed_at DATETIME2,
    
    created_at DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME(),
    
    CONSTRAINT FK_Event_Agent FOREIGN KEY (source_agent_id) REFERENCES dbo.Agent(agent_id),
    
    INDEX IX_Event_Type (event_type),
    INDEX IX_Event_Aggregate (aggregate_type, aggregate_id),
    INDEX IX_Event_Timestamp (event_timestamp),
    INDEX IX_Event_Category (event_category)
);

-- ----------------------------------------------------------------
-- Workflow Execution
-- ----------------------------------------------------------------
CREATE TABLE dbo.WorkflowExecution (
    execution_id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
    workflow_name NVARCHAR(100) NOT NULL,
    workflow_version NVARCHAR(20),
    
    trigger_type NVARCHAR(30) NOT NULL CHECK (trigger_type IN ('Manual', 'API', 'Event', 'Schedule', 'Copilot')),
    trigger_source NVARCHAR(200),
    
    input_data NVARCHAR(MAX) CHECK (ISJSON(input_data) = 1),
    output_data NVARCHAR(MAX) CHECK (ISJSON(output_data) = 1),
    
    status NVARCHAR(30) NOT NULL DEFAULT 'Running' CHECK (status IN ('Running', 'Completed', 'Failed', 'Cancelled')),
    start_time DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME(),
    end_time DATETIME2,
    duration_ms AS DATEDIFF(MILLISECOND, start_time, ISNULL(end_time, SYSUTCDATETIME())),
    
    steps_executed NVARCHAR(MAX) CHECK (ISJSON(steps_executed) = 1),
    decision_points NVARCHAR(MAX) CHECK (ISJSON(decision_points) = 1),
    errors NVARCHAR(MAX) CHECK (ISJSON(errors) = 1),
    cost_estimate DECIMAL(10, 4),
    
    created_at DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME(),
    
    INDEX IX_Workflow_Name (workflow_name),
    INDEX IX_Workflow_Status (status),
    INDEX IX_Workflow_Time (start_time, end_time),
    INDEX IX_Workflow_Trigger (trigger_type, trigger_source)
);

-- ----------------------------------------------------------------
-- Workflow Step
-- ----------------------------------------------------------------
CREATE TABLE dbo.WorkflowStep (
    step_id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
    execution_id UNIQUEIDENTIFIER NOT NULL,
    agent_id UNIQUEIDENTIFIER,
    
    step_name NVARCHAR(100) NOT NULL,
    step_order INT NOT NULL,
    
    input_data NVARCHAR(MAX) CHECK (ISJSON(input_data) = 1),
    output_data NVARCHAR(MAX) CHECK (ISJSON(output_data) = 1),
    
    status NVARCHAR(30) NOT NULL DEFAULT 'Running' CHECK (status IN ('Running', 'Completed', 'Failed', 'Skipped')),
    start_time DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME(),
    end_time DATETIME2,
    duration_ms AS DATEDIFF(MILLISECOND, start_time, ISNULL(end_time, SYSUTCDATETIME())),
    
    token_count INT,
    decision_made NVARCHAR(MAX),
    confidence_score INT CHECK (confidence_score BETWEEN 0 AND 100),
    rationale NVARCHAR(MAX),
    errors NVARCHAR(MAX) CHECK (ISJSON(errors) = 1),
    
    CONSTRAINT FK_Step_Execution FOREIGN KEY (execution_id) REFERENCES dbo.WorkflowExecution(execution_id) ON DELETE CASCADE,
    CONSTRAINT FK_Step_Agent FOREIGN KEY (agent_id) REFERENCES dbo.Agent(agent_id),
    
    INDEX IX_Step_Execution (execution_id, step_order),
    INDEX IX_Step_Agent (agent_id),
    INDEX IX_Step_Status (status)
);

-- ================================================================
-- VIEWS FOR COMMON QUERIES
-- ================================================================

-- Active Policies with Customer Info
GO
CREATE VIEW dbo.vw_ActivePolicies AS
SELECT 
    p.policy_id,
    p.policy_number,
    p.coverage_type,
    p.coverage_amount,
    p.annual_premium,
    p.status,
    c.customer_id,
    c.first_name,
    c.last_name,
    c.email,
    c.risk_profile,
    pr.product_name,
    pr.category
FROM dbo.Policy p
JOIN dbo.Customer c ON p.customer_id = c.customer_id
JOIN dbo.Product pr ON p.product_id = pr.product_id
WHERE p.status = 'Active';

-- Claims Summary
GO
CREATE VIEW dbo.vw_ClaimsSummary AS
SELECT 
    cl.claim_id,
    cl.claim_number,
    cl.claim_type,
    cl.status,
    cl.claimed_amount,
    cl.settled_amount,
    cl.fraud_score,
    p.policy_number,
    c.first_name + ' ' + c.last_name AS customer_name,
    c.email AS customer_email,
    cl.incident_date,
    cl.reported_date,
    cl.settlement_date
FROM dbo.Claim cl
JOIN dbo.Policy p ON cl.policy_id = p.policy_id
JOIN dbo.Customer c ON cl.customer_id = c.customer_id;

-- Agent Performance
GO
CREATE VIEW dbo.vw_AgentPerformance AS
SELECT 
    a.agent_id,
    a.agent_name,
    a.agent_type,
    a.agent_role,
    COUNT(DISTINCT ws.execution_id) AS workflows_executed,
    AVG(ws.duration_ms) AS avg_step_duration_ms,
    AVG(ws.confidence_score) AS avg_confidence_score,
    SUM(ws.token_count) AS total_tokens_used
FROM dbo.Agent a
LEFT JOIN dbo.WorkflowStep ws ON a.agent_id = ws.agent_id
WHERE a.is_active = 1
GROUP BY a.agent_id, a.agent_name, a.agent_type, a.agent_role;

-- ================================================================
-- STORED PROCEDURES
-- ================================================================

-- Get Customer Portfolio
GO
CREATE PROCEDURE dbo.sp_GetCustomerPortfolio
    @customer_id UNIQUEIDENTIFIER
AS
BEGIN
    SET NOCOUNT ON;
    
    -- Customer details
    SELECT * FROM dbo.Customer WHERE customer_id = @customer_id;
    
    -- Active policies
    SELECT * FROM dbo.Policy WHERE customer_id = @customer_id AND status = 'Active';
    
    -- Recent claims
    SELECT TOP 10 * FROM dbo.Claim WHERE customer_id = @customer_id ORDER BY reported_date DESC;
    
    -- Recent interactions
    SELECT TOP 10 * FROM dbo.Interaction WHERE customer_id = @customer_id ORDER BY interaction_date DESC;
END;

-- Record Workflow Execution
GO
CREATE PROCEDURE dbo.sp_RecordWorkflowExecution
    @workflow_name NVARCHAR(100),
    @trigger_type NVARCHAR(30),
    @trigger_source NVARCHAR(200),
    @input_data NVARCHAR(MAX),
    @execution_id UNIQUEIDENTIFIER OUTPUT
AS
BEGIN
    SET NOCOUNT ON;
    
    INSERT INTO dbo.WorkflowExecution (workflow_name, trigger_type, trigger_source, input_data)
    VALUES (@workflow_name, @trigger_type, @trigger_source, @input_data);
    
    SET @execution_id = SCOPE_IDENTITY();
    
    SELECT @execution_id AS execution_id;
END;

-- ================================================================
-- SAMPLE DATA FOR TESTING
-- ================================================================

-- Insert sample agents
INSERT INTO dbo.Agent (agent_type, agent_name, agent_role, is_active, capabilities)
VALUES 
    ('AI_Agent', 'Quote Agent', 'Quote', 1, '["quote_generation", "risk_assessment"]'),
    ('AI_Agent', 'Underwriting Agent', 'Underwriting', 1, '["risk_evaluation", "decision_making"]'),
    ('AI_Agent', 'Claims Agent', 'Claims', 1, '["claim_processing", "settlement_calculation"]'),
    ('AI_Agent', 'Fraud Detection Agent', 'Fraud', 1, '["fraud_analysis", "pattern_detection"]'),
    ('System', 'System', 'Admin', 1, '["system_operations"]');

PRINT 'Database schema created successfully!';
PRINT 'Tables: Customer, Agent, Product, Policy, Claim, PremiumTransaction, Interaction, Document, Event, WorkflowExecution, WorkflowStep';
PRINT 'Views: vw_ActivePolicies, vw_ClaimsSummary, vw_AgentPerformance';
PRINT 'Stored Procedures: sp_GetCustomerPortfolio, sp_RecordWorkflowExecution';
