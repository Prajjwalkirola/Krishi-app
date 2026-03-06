-- Create database schema for KRISHI application
-- Safe to run multiple times (idempotent)

-- Create farmers table
CREATE TABLE IF NOT EXISTS farmers (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    phone VARCHAR(15) UNIQUE NOT NULL,
    village VARCHAR(255),
    district VARCHAR(255),
    state VARCHAR(255),
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION,
    active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create crops table
CREATE TABLE IF NOT EXISTS crops (
    id SERIAL PRIMARY KEY,
    crop_name VARCHAR(255) NOT NULL,
    season VARCHAR(50),
    area_in_acres DOUBLE PRECISION NOT NULL,
    sowing_date DATE NOT NULL,
    active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    farmer_id INTEGER REFERENCES farmers(id) ON DELETE CASCADE
);

-- Create crop_tasks table
CREATE TABLE IF NOT EXISTS crop_tasks (
    id SERIAL PRIMARY KEY,
    task_type VARCHAR(50) NOT NULL,
    due_date DATE NOT NULL,
    completed BOOLEAN DEFAULT FALSE,
    active BOOLEAN DEFAULT TRUE,
    crop_id INTEGER REFERENCES crops(id) ON DELETE CASCADE
);

-- Create prediction_logs table
CREATE TABLE IF NOT EXISTS prediction_logs (
    id SERIAL PRIMARY KEY,
    prediction_type VARCHAR(50) NOT NULL,
    request_data TEXT,
    response_data TEXT,
    confidence DOUBLE PRECISION,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_farmers_phone ON farmers(phone);
CREATE INDEX IF NOT EXISTS idx_farmers_active ON farmers(active);
CREATE INDEX IF NOT EXISTS idx_crops_farmer_id ON crops(farmer_id);
CREATE INDEX IF NOT EXISTS idx_crops_active ON crops(active);
CREATE INDEX IF NOT EXISTS idx_crop_tasks_crop_id ON crop_tasks(crop_id);
CREATE INDEX IF NOT EXISTS idx_crop_tasks_active ON crop_tasks(active);
CREATE INDEX IF NOT EXISTS idx_prediction_logs_type ON prediction_logs(prediction_type);

-- Insert sample data (optional, for testing)
INSERT INTO farmers (name, phone, village, district, state, latitude, longitude)
VALUES ('John Doe', '1234567890', 'Village A', 'District X', 'State Y', 28.6139, 77.2090)
ON CONFLICT (phone) DO NOTHING;
