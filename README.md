# Agritech Monkey Detection System

This project helps Indian farmers by triggering an alert and a dummy fire shot whenever a monkey is detected in the farm. It uses a Raspberry Pi 4B, a camera module, and a custom-made hardware for making loud gunshot noises.

## Prerequisites

- Raspberry Pi 4B with a compatible case (optional)
- Raspberry Pi Camera Module
- microSD card (8GB or larger)
- USB-C power adapter (5.1V/3A)
- Monitor, keyboard, and mouse for Raspberry Pi setup
- Internet connection (Wi-Fi)

## Raspberry Pi Setup

1. Assemble the Raspberry Pi:
   a. Attach the Raspberry Pi to its case (if provided).
   b. Connect the camera module to the Raspberry Pi's camera connector (CSI port).

2. Install Raspberry Pi OS (formerly Raspbian) on a microSD card:
   a. Download the Raspberry Pi Imager from the official Raspberry Pi website (https://www.raspberrypi.org/software/).
   b. Insert a microSD card (8GB or larger) into your computer.
   c. Open the Raspberry Pi Imager and choose the "Raspberry Pi OS (32-bit)" as the operating system.
   d. Select the microSD card and click "Write" to flash the Raspberry Pi OS onto the card.

3. Set up the Raspberry Pi:
   a. Insert the microSD card with Raspberry Pi OS into the Raspberry Pi.
   b. Connect the Raspberry Pi to a monitor, keyboard, and mouse.
   c. Connect the Raspberry Pi to a power source using a USB-C power adapter (5.1V/3A).
   d. Turn on the Raspberry Pi and follow the on-screen prompts to complete the setup process, including connecting to a Wi-Fi network.

4. Enable the camera interface:
   a. Open the Raspberry Pi Configuration tool by clicking the Raspberry icon > Preferences > Raspberry Pi Configuration.
   b. In the "Interfaces" tab, enable the "Camera" option.
   c. Click "OK" and reboot the Raspberry Pi when prompted.

5. Prepare the Raspberry Pi for the Agritech project:
   a. Open a terminal and install the necessary tools:

   ```bash
   sudo apt-get update
   sudo apt-get install -y unzip zip

## Agritech Project Setup

1. Transfer the `agritech_project.zip` file to the Raspberry Pi. You can use a USB flash drive, email, or file-sharing services like Dropbox or Google Drive.
2. Extract the agritech_project.zip file to a directory on the Raspberry Pi:
    ```bash
    unzip agritech_project.zip -d /path/to/target/directory
    ```
3. Change the directory to the extracted agritech_project folder:
    ```bash
    cd /path/to/target/directory/agritech_project
    ```
4. Make the install.sh script executable:
    ```bash
    chmod +x install.sh
    ```
5. Run the install.sh script to install dependencies, set up the Python virtual environment, and configure the systemd service:
    ```bash
    ./install.sh
    ```
The Agritech Monkey Detection System is now installed and running on the Raspberry Pi. If you encounter any issues during the setup process, please refer to the error messages displayed in the terminal and try to resolve the problem accordingly.