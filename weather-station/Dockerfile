FROM php:8.2-apache

# Install system dependencies
RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    python3-serial \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
RUN pip3 install --break-system-packages pyserial

# Install PHP extensions
RUN docker-php-ext-install mysqli && docker-php-ext-enable mysqli

# Configure Apache
RUN a2enmod rewrite
RUN a2enmod headers

# Copy web files
COPY ./switch_control_system/src/ /var/www/html/

# Create directory for Python bridge
RUN mkdir -p /app/arduino

# Copy Python bridge
COPY "arduino/weather_station_bridge.py" /app/arduino/
COPY "arduino/led.py" /app/arduino/

# Create startup script
COPY docker-entrypoint.sh /usr/local/bin/
RUN chmod +x /usr/local/bin/docker-entrypoint.sh

# Expose ports
EXPOSE 80

# Set working directory
WORKDIR /var/www/html

# Start services
CMD ["/usr/local/bin/docker-entrypoint.sh"]
