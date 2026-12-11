-- WhatsApp Sender 2.0: sample data for existing five tables
USE whatsapp_sender_v2;
START TRANSACTION;

INSERT INTO activation_keys (activation_key, username, machine_id, status, expires_at)
VALUES ('1234', 'Enough', '72d6f389-98f6-4720-b0e6-2745f6b69cf5', 'Active', '2027-12-31')
ON DUPLICATE KEY UPDATE username=VALUES(username), machine_id=VALUES(machine_id),
 status=VALUES(status), expires_at=VALUES(expires_at);

-- Pending placeholders only; do not mark as connected.
INSERT INTO whatsapp_connections (phone_number, connection_method, status, is_active)
SELECT '', 'QR Code', 'Pending', 0 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM whatsapp_connections WHERE connection_method='QR Code');
INSERT INTO whatsapp_connections (phone_number, connection_method, status, is_active)
SELECT '', 'Phone Number', 'Pending', 0 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM whatsapp_connections WHERE connection_method='Phone Number');
INSERT INTO whatsapp_connections (phone_number, connection_method, status, is_active)
SELECT '', 'Cloud API', 'Pending', 0 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM whatsapp_connections WHERE connection_method='Cloud API');

INSERT INTO antiban_settings (safety_profile, min_delay, max_delay, random_delay,
 max_messages_per_hour, max_messages_per_day, auto_pause, typing_simulation,
 simulate_reading, business_hours_only, skip_recent_contacts, risk_level)
SELECT 'Conservative', 30, 90, 0, 20, 100, 1, 0, 0, 0, 1, 'Low' FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM antiban_settings);

-- Cancelled sample with no consent: cannot be picked up for sending.
SET @seed_campaign = '00000000-0000-4000-8000-000000000001';
INSERT INTO bulk_messages (contact_name, phone_number, variable_data, message_text,
 attachment, min_delay, max_delay, send_status)
SELECT 'Test Contact', '27000000000', '{"Name":"Test Contact"}',
 'Hello, this is a test message.', NULL, 30, 90, 'Cancelled' FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM message_jobs WHERE campaign_id=@seed_campaign);
SET @inserted = ROW_COUNT();
SET @message_id = LAST_INSERT_ID();
INSERT INTO message_jobs (message_id, campaign_id, scheduled_at, mode, consent_confirmed, template_params)
SELECT @message_id, @seed_campaign, NOW(), 'manual', 0, '[]' FROM DUAL WHERE @inserted=1;

COMMIT;
SELECT * FROM activation_keys;
SELECT * FROM whatsapp_connections;
SELECT * FROM antiban_settings;
SELECT * FROM bulk_messages;
SELECT * FROM message_jobs;
