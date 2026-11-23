
#!/usr/bin/env bash
set -euo pipefail

SOURCE_KEY="/opt/airflow/secrets/job_market_private.p8"
SECURE_DIR="/tmp/snowflake_keys"
SECURE_KEY="$SECURE_DIR/job_market_private.p8"

# Create a private directory.
mkdir -p "$SECURE_DIR"
chmod 700 "$SECURE_DIR"

# Copy the mounted key with restrictive permissions.
install -m 600 "$SOURCE_KEY" "$SECURE_KEY"

# Tell Python where to find the secure copy.
export SNOWFLAKE_PRIVATE_KEY_PATH="$SECURE_KEY"

echo "Snowflake private key prepared securely."

# Start the original Airflow command.
exec "$@"
