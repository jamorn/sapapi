# Raspberry Pi Setup for SAP API Project

This guide provides step-by-step instructions to set up a Raspberry Pi for running the SAP API project and serving a frontend using Vanilla JavaScript + HTML/CSS.

---

## **1. Hardware Requirements**
- Raspberry Pi 5
- 16GB RAM
- 120GB NVMe SSD
- Power supply and network connection (Ethernet or Wi-Fi)

---

## **2. Install Raspberry Pi OS**
1. Download the latest Raspberry Pi OS from [Raspberry Pi Downloads](https://www.raspberrypi.com/software/).
2. Flash the OS to an SD card using tools like [Raspberry Pi Imager](https://www.raspberrypi.com/software/).
3. Boot the Raspberry Pi and complete the initial setup.

---

## **3. Install Docker**
1. Update the system:
   ```bash
   sudo apt-get update && sudo apt-get upgrade -y
   ```
2. Install Docker:
   ```bash
   curl -fsSL https://get.docker.com -o get-docker.sh
   sudo sh get-docker.sh
   ```
3. Add the `pi` user to the Docker group:
   ```bash
   sudo usermod -aG docker pi
   ```
4. Verify Docker installation:
   ```bash
   docker --version
   ```

---

## **4. Deploy the SAP API Project**
1. Copy the project files to the Raspberry Pi:
   ```bash
   scp -r /path/to/project pi@<raspberry-pi-ip>:/home/pi/
   ```
2. Build the Docker image:
   ```bash
   cd /home/pi/Project2025/PythonProject/pythonSAPapi
   docker build -t sapapi:latest .
   ```
3. Run the Docker container:
   ```bash
   docker run -d --name sapapi-container -p 8000:8000 sapapi:latest
   ```
4. Verify the API is running:
   ```bash
   curl http://<raspberry-pi-ip>:8000/health
   ```

---

## **5. Create Frontend with Vanilla JavaScript**
1. Create a folder for the frontend:
   ```bash
   mkdir -p /home/pi/frontend
   ```
2. Add the following `index.html` file:
   ```html
   <!DOCTYPE html>
   <html>
   <head>
       <title>SAP API Frontend</title>
   </head>
   <body>
       <h1>IBOM Data</h1>
       <div id="data"></div>
       <script>
           fetch('http://<raspberry-pi-ip>:8000/api/Ibom/getIbom')
               .then(response => response.json())
               .then(data => {
                   document.getElementById('data').innerText = JSON.stringify(data, null, 2);
               });
       </script>
   </body>
   </html>
   ```
3. Serve the frontend using a simple HTTP server:
   ```bash
   cd /home/pi/frontend
   python3 -m http.server 8080
   ```
4. Access the frontend in a browser:
   ```
   http://<raspberry-pi-ip>:8080
   ```

---

## **6. Backup and Restore**
### Backup Docker Image:
```bash
docker save -o sapapi_image.tar sapapi:latest
```
### Restore Docker Image:
```bash
docker load -i sapapi_image.tar
```

---

## **7. Maintenance**
- Check Docker container status:
  ```bash
  docker ps
  ```
- View logs:
  ```bash
  docker logs sapapi-container
  ```
- Restart the container:
  ```bash
  docker restart sapapi-container
  ```

---

This setup ensures the SAP API and frontend are running efficiently on Raspberry Pi with minimal dependencies.
