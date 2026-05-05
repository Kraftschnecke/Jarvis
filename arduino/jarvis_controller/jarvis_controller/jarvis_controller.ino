#include <DHT.h>

#define DHTPIN 2
#define DHTTYPE DHT11
#define LEDPIN 52
#define AUTOLEDPIN 50

int a=7; 
int b=6; 
int c=5; 
int d=11; 
int e=10; 
int f=8; 
int g=9; 
int dp=4; 

unsigned long lastHeartbeat = 0;
const unsigned long timeout = 15000;
unsigned long lastSensorSend = 0;
const unsigned long sensorInterval = 2000;
bool ledState = false;
bool autoMode = true;
float temThreshold = 19.0;
float humThreshold = 60.0;
float currentTmp = 0;


DHT dht(DHTPIN, DHTTYPE);

void clearDisplay(void) 
{ 
    digitalWrite(a,LOW);
    digitalWrite(b,LOW);
    digitalWrite(g,LOW);
    digitalWrite(c,LOW);
    digitalWrite(d,LOW);  
    digitalWrite(e,LOW);  
    digitalWrite(f,LOW);  
}

void display1(void) 
{
    clearDisplay();
    digitalWrite(b,HIGH);
    digitalWrite(c,HIGH);
} 
//display number2
void display2(void) 
{
    clearDisplay();
    digitalWrite(a,HIGH);
    digitalWrite(b,HIGH);

    digitalWrite(g,HIGH);
    digitalWrite(e,HIGH);
    digitalWrite(d,HIGH);
}
  
// display number3
void display3(void) 
{ 
    clearDisplay();
    digitalWrite(a,HIGH);
    digitalWrite(b,HIGH);   
    digitalWrite(c,HIGH);
    digitalWrite(d,HIGH);
    digitalWrite(g,HIGH);
} 
// display number4
void display4(void) 
{
    clearDisplay();
    digitalWrite(f,HIGH);
    digitalWrite(b,HIGH);
    digitalWrite(g,HIGH);
    digitalWrite(c,HIGH);
  
} 
// display number5
void display5(void)
  
{ 
    clearDisplay();
    digitalWrite(a,HIGH);
    digitalWrite(f,HIGH);
    digitalWrite(g,HIGH);
    digitalWrite(c,HIGH);
    digitalWrite(d,HIGH);
} 
// display number6
void
  display6(void) 
{ 
    clearDisplay();
    digitalWrite(a,HIGH);
    digitalWrite(f,HIGH);
    digitalWrite(g,HIGH);
    digitalWrite(c,HIGH);
    digitalWrite(d,HIGH);  
    digitalWrite(e,HIGH);  
} 
// display number7
void display7(void) 
{   
    clearDisplay();
    digitalWrite(a,HIGH);
    digitalWrite(b,HIGH);
    digitalWrite(c,HIGH);
}
  
// display number8
void display8(void) 
{ 
    clearDisplay();
    digitalWrite(a,HIGH);
    digitalWrite(b,HIGH);
    digitalWrite(g,HIGH);
    digitalWrite(c,HIGH);
    digitalWrite(d,HIGH);  
    digitalWrite(e,HIGH);  
    digitalWrite(f,HIGH); 
} 

void display9(void)
{ 
    clearDisplay();
    digitalWrite(a,HIGH);
    digitalWrite(b,HIGH);
    digitalWrite(g,HIGH);
    digitalWrite(c,HIGH);
    digitalWrite(d,HIGH);  
    digitalWrite(f,HIGH);  
} 

void display0(void) 
{ 
    clearDisplay();
    digitalWrite(a,HIGH);
    digitalWrite(b,HIGH);
    digitalWrite(c,HIGH);
    digitalWrite(d,HIGH);  
    digitalWrite(e,HIGH);
    digitalWrite(f,HIGH);  
} 


void setup() {
  Serial.begin(9600);
  dht.begin();

  pinMode(LEDPIN, OUTPUT);
  digitalWrite(LEDPIN, LOW);

  pinMode(AUTOLEDPIN, OUTPUT);
  digitalWrite(AUTOLEDPIN, LOW);

  for(int i=4;i<=11;i++)
    pinMode(i,OUTPUT);

  display0();
}

void loop() {

  unsigned long currentMillis = millis();

  // 1️⃣ Sensor senden
  if (currentMillis - lastSensorSend >= sensorInterval) {
    lastSensorSend = currentMillis;

    float h = dht.readHumidity();
    currentTmp = dht.readTemperature();

    if (!isnan(currentTmp) && !isnan(h)) {
      Serial.print("TEMP: ");
      Serial.print(currentTmp);
      Serial.print("; HUM: ");
      Serial.println(h);
    }
  }

  // 2️⃣ Serial Commands
  if (Serial.available()) {
    String cmd = Serial.readString();
    cmd.trim();
    cmd.toLowerCase();

    if (cmd.indexOf("#alive") >= 0) {
      lastHeartbeat = millis();
    }

    if (cmd.indexOf("on") >= 0) {
      digitalWrite(LEDPIN, HIGH);
      ledState = true;
    }
    else if (cmd.indexOf("off") >= 0) {
      digitalWrite(LEDPIN, LOW);
      ledState = false;
    }
    else if (cmd.indexOf("blink") >= 0) {
      bool prevState = ledState;
      for (int i = 0; i < 3; i++) {
        digitalWrite(LEDPIN, HIGH);
        delay(200);
        digitalWrite(LEDPIN, LOW);
        delay(200);
      }
      if (prevState) {
        digitalWrite(LEDPIN, HIGH);
      }
      else {
        digitalWrite(LEDPIN, LOW);
      }
    }
    else if (cmd.indexOf("automode_on") >= 0) {
      autoMode = true;
    }
    else if (cmd.indexOf("automode_off") >= 0) {
      autoMode = false;
      digitalWrite(AUTOLEDPIN, LOW);
    }
  }

  // 3️⃣ Server Status Anzeige 
  if (millis() - lastHeartbeat < timeout) {
    display1();
  } else {
    display0();
  }

  // 4 AUTO-LOGIK
  if (autoMode) {
    if (currentTmp < temThreshold) {
      digitalWrite(AUTOLEDPIN, HIGH);
    }
    else {
      digitalWrite(AUTOLEDPIN, LOW);
    }
  } 
}