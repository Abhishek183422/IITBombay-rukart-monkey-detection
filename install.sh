#!/bin/bash

set -e

if [ "$EUID" -ne 0 ]; then
    echo "Please run the script as root or with sudo."
    exit 1
fi


# Function to handle errors and display an error message
error() {
    echo "Error: $1"
    exit 1
}

# Update package lists and install required dependencies
sudo apt-get update || error "Failed to update package lists"
sudo apt-get install -y python3-venv libopencv-core4.5 libopencv-imgproc4.5 libopencv-highgui4.5 || error "Failed to install required dependencies"

# Check if a virtual environment exists and remove it if necessary
if [ -d "venv" ]; then
    read -p "A virtual environment already exists. Do you want to remove and recreate it? [Y/n] " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        rm -rf venv
    else
        error "Aborted due to existing virtual environment"
    fi
fi

# Set up Python virtual environment and install required Python packages
python3 -m venv venv || error "Failed to create virtual environment"
source venv/bin/activate
pip3 install -r requirements.txt || error "Failed to install Python packages"

# Make the start_agritech.sh script executable
chmod +x start_agritech.sh

# Create systemd service file
sudo bash -c "cat > /etc/systemd/system/agritech.service" << EOL
[Unit]
Description=Agritech Monkey Detection System
After=network.target

[Service]
User=$(whoami)
WorkingDirectory=$(pwd)
ExecStart=/bin/bash -c 'cd $(dirname $(readlink -f $0)) && source venv/bin/activate && ./start_agritech.sh'
StandardOutput=inherit
StandardError=inherit
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOL

# Enable and start the systemd service
sudo systemctl enable agritech.service || error "Failed to enable systemd service"
sudo systemctl start agritech.service || error "Failed to start systemd service"

# Verify that the service is running
sudo systemctl status agritech.service || error "Systemd service not running correctly"

echo "Installation and setup complete! Agritech application is now running as a systemd service."
