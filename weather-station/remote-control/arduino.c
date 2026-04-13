    #include <IRremote.h>

    #define irPin 3
    int t1, t2;
    void setup() {
        
        // put your setup code here, to run once:
        Serial.begin(9600);
        IrReceiver.begin(irPin);
        t1=millis();
        pinMode(11, OUTPUT);
        pinMode(12, OUTPUT);
        pinMode(13, OUTPUT);
        
    }

    void loop() {
        // put your main code here, to run repeatedly:
        if (IrReceiver.decode()) {
            t2=millis();
            if(t2-t1 > 1000) {
                t1=t2;
                uint8_t code = IrReceiver.decodedIRData.command;
                if(code == 0xC) {
                    // Handle code 1
                    Serial.println("Code 1");
                    digitalWrite(13, HIGH);
                }
                else if(code == 0x18) {
                    // Handle code 2
                    Serial.println("Code 2");
                    digitalWrite(12, HIGH);
                }
                else if(code == 0x5E) {
                    // Handle code 3
                    Serial.println("Code 3");
                    digitalWrite(11, HIGH);
                }
                else {
                    // Handle unknown code
                    Serial.println("Unknown code");
                }
                Serial.print("Code: ");
                Serial.println(code, HEX);
            }
            IrReceiver.resume();

            
        }

    }

