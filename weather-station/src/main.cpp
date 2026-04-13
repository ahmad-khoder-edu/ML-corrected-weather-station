#include <IRremote.h>
#include <DHT.h>

#define IR_PIN 3
#define DHT_PIN 7
#define DHT_TYPE DHT11
#define WATER_SENSOR_PIN A0
#define RESISTANCE_SENSOR_PIN A1
#define INTERNAL_PULLUP_RESISTANCE 30000  // Approx 30kΩ internal pull-up

#define LED1_PIN 11
#define LED2_PIN 12
#define LED3_PIN 13

DHT dht(DHT_PIN, DHT_TYPE);

struct LEDState {
  bool led1;
  bool led2;
  bool led3;
};

LEDState ledState = {false, false, false};

unsigned long lastSensorRead = 0;
const unsigned long SENSOR_READ_INTERVAL = 2000;

// Function declarations
void handleIRRemote();
void handleSerialCommands();
void sendSensorData();
void toggleLED(int ledNum);
void setLED(int ledNum, bool state);
void updateLEDs();
void sendLEDStates();

void setup() {
  Serial.begin(9600);
  
  // Initialize IR receiver
  IrReceiver.begin(IR_PIN);
  
  // Initialize DHT sensor
  dht.begin();
  
  // Initialize LED pins
  pinMode(LED1_PIN, OUTPUT);
  pinMode(LED2_PIN, OUTPUT);
  pinMode(LED3_PIN, OUTPUT);
  
  // Initialize water sensor pin
  pinMode(WATER_SENSOR_PIN, INPUT);
  
  // Initialize resistance sensor pin with internal pull-up
  pinMode(RESISTANCE_SENSOR_PIN, INPUT_PULLUP);
  
  // Set initial LED states
  updateLEDs();
  
  Serial.println("Weather Station initialized");
}

void loop() {
  handleIRRemote();
  handleSerialCommands();
  sendSensorData();
  delay(50);
}

void handleIRRemote() {
  if (IrReceiver.decode()) {
    uint8_t code = IrReceiver.decodedIRData.command;
    
    switch(code) {
      case 0xC:   // Button 1
        toggleLED(1);
        Serial.println("IR: Button 1 pressed");
        break;
      case 0x18:  // Button 2
        toggleLED(2);
        Serial.println("IR: Button 2 pressed");
        break;
      case 0x5E:  // Button 3
        toggleLED(3);
        Serial.println("IR: Button 3 pressed");
        break;
    }
    
    IrReceiver.resume();
  }
}

void handleSerialCommands() {
  if (Serial.available() > 0) {
    String command = Serial.readStringUntil('\n');
    command.trim();
    
    if (command.startsWith("LED")) {
      int ledNum = command.substring(3).toInt();
      toggleLED(ledNum);
    } else if (command.startsWith("SET")) {
      // Format: SET1:1, SET2:0, SET3:1 (LED number:state)
      int ledNum = command.substring(3, 4).toInt();
      int state = command.substring(5).toInt();
      setLED(ledNum, state == 1);
    }
  }
}

void toggleLED(int ledNum) {
  switch(ledNum) {
    case 1:
      ledState.led1 = !ledState.led1;
      break;
    case 2:
      ledState.led2 = !ledState.led2;
      break;
    case 3:
      ledState.led3 = !ledState.led3;
      break;
  }
  updateLEDs();
  sendLEDStates();
}

void setLED(int ledNum, bool state) {
  switch(ledNum) {
    case 1:
      ledState.led1 = state;
      break;
    case 2:
      ledState.led2 = state;
      break;
    case 3:
      ledState.led3 = state;
      break;
  }
  updateLEDs();
  sendLEDStates();
}

void updateLEDs() {
  digitalWrite(LED1_PIN, ledState.led1 ? HIGH : LOW);
  digitalWrite(LED2_PIN, ledState.led2 ? HIGH : LOW);
  digitalWrite(LED3_PIN, ledState.led3 ? HIGH : LOW);
}

void sendLEDStates() {
  Serial.print("LEDS:");
  Serial.print(ledState.led1 ? "1" : "0");
  Serial.print(",");
  Serial.print(ledState.led2 ? "1" : "0");
  Serial.print(",");
  Serial.println(ledState.led3 ? "1" : "0");
}

void sendSensorData() {
  unsigned long currentTime = millis();
  if (currentTime - lastSensorRead >= SENSOR_READ_INTERVAL) {
    lastSensorRead = currentTime;
    
    // Read DHT11 sensor
    float humidity = dht.readHumidity();
    float temperature = dht.readTemperature();
    
    // Check if sensor readings are valid
    bool humidityValid = !isnan(humidity);
    bool temperatureValid = !isnan(temperature);
    
    // Read water sensor
    int waterLevel = analogRead(WATER_SENSOR_PIN);
    bool waterValid = (waterLevel >= 0 && waterLevel <= 1023);
    
    // Measure resistance using internal pull-up resistor
    int resistanceVoltage = analogRead(RESISTANCE_SENSOR_PIN);
    float resistanceOhms = 0;
    bool resistanceValid = false;
    
    if (resistanceVoltage > 0 && resistanceVoltage < 1023) {
      // Calculate resistance using internal pull-up voltage divider
      // R_sensor = R_pullup * (V_in / V_measured - 1)
      // V_in = 5V, V_measured = (resistanceVoltage / 1024) * 5V
      float voltageRatio = 1024.0 / resistanceVoltage;
      resistanceOhms = INTERNAL_PULLUP_RESISTANCE * (voltageRatio - 1);
      resistanceValid = true;
    }
    
    // Send sensor data over serial as JSON
    Serial.print("{\"raw\":");
    Serial.print(waterLevel);
    Serial.print(",\"t\":");
    if (temperatureValid) {
      Serial.print(temperature, 1);
    } else {
      Serial.print("null");
    }
    Serial.print(",\"h\":");
    if (humidityValid) {
      Serial.print(humidity, 1);
    } else {
      Serial.print("null");
    }
    Serial.print(",\"r\":");
    if (resistanceValid) {
      Serial.print(resistanceOhms, 1);
    } else {
      Serial.print("null");
    }
    Serial.println("}");
  }
}
