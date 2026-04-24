from flask import Flask, render_template, request
import joblib

app = Flask(__name__)

model = joblib.load("sms_model.pkl")
vectorizer = joblib.load("vectorizer.pkl")

@app.route("/") #HomePage 
def home():
    return render_template("home.html")

@app.route('/prequiz')
def prequiz():
    return render_template("prequiz.html")

@app.route("/startpage")
def startpage():
    return render_template("startpage.html")

@app.route("/module1")
def module1():
    return render_template("module1.html")

@app.route("/module2")
def module2():
    return render_template("module2.html")

@app.route("/module3")
def module3():
    return render_template("module3.html")

@app.route("/module4")
def module4():
    return render_template("module4.html")

@app.route("/progress")
def progress():
    return render_template("progress.html")

@app.route("/quiz")
def quiz():
    return render_template("quiz.html")

@app.route("/detector", methods=["GET", "POST"]) #detetciontool
def detector():
    result_text = None
    color = None
    message=""
    
    probability= 0
    probability_percent = 0
    angle = 0 

    identified_signs = []
    advice_actions = []
    trigger_words = []
    
    explanation = ""
    highlighted_message = ""
    
    if request.method == "POST":
        
        message = request.form["message"].lower()
        vector = vectorizer.transform([message])
        message_lower = message
        
        probability = model.predict_proba(vector)[0][1]
        
        strong_signals = 0
        weak_signals = 0
        
        safe_words = ["hello", "hi", "hey", "thanks", "okay", "ok"]
        if any(word in message for word in safe_words) and strong_signals ==0:
            probability *= 0.7
            
        casual_patterns = ["im", "i am" , "we are" , "we going", "lets", "going to", "see you", "coming", "wanna"]
        
        if any(p in message_lower for p in casual_patterns) and strong_signals == 0:
            probability *= 0.3
            
            
        if "urgent" in message_lower:
            probability +=0.05
            strong_signals += 1
            identified_signs.append("Urgency used to pressure action")
            trigger_words.append("urgent")
            
        if "http" in message_lower:
            probability +=0.07
            strong_signals += 1
            identified_signs.append("Suspicious links are included")
            trigger_words.append ("link")
        
        
        if "verify" in message_lower or "confirm" in message_lower:
            probability += 0.03
            weak_signals +=1
            identified_signs.append("Requests to verify or confirm personal information")
            trigger_words.append("verify")
        
        if "suspended" in message_lower or "locked" in message_lower:
            probability += 0.06
            strong_signals += 1
            if "Threats about account suspension or security issues" not in identified_signs:
                identified_signs.append("Threats about account suspension or security issues")
            trigger_words.extend(["suspended", "locked"])
            
            
        if "click" in message_lower:
            probability += 0.02
            weak_signals += 1
            trigger_words.append("click")
        
        if "bank" in message_lower:
            probability +=0.05
            weak_signals += 1
            identified_signs.append("Impersonation of financial institutions")
        
        if "immediately" in message_lower or "now" in message_lower:
            probability += 0.03
            weak_signals += 1
            identified_signs.append("Pressure tactics requiring immediate action")
            trigger_words.extend(["immediately", "now"])
            
        if "won" in message_lower or "prize" in message_lower:
            identified_signs.append("To good to be true reward or prize offer")
            trigger_words.append("prize")
            
        if "parcel" in message_lower or "delivery" in message_lower:
            probability += 0.03
            weak_signals += 1
            identified_signs.append("Delivery related message often used in smishing attacks")
            
        if "support" in message_lower or "service" in message_lower or "customer" in message_lower:
            probability += 0.05
            weak_signals += 1
            identified_signs.append("Impersonation of customer support services")
            
        if "government" in message_lower or "hmrc" in message_lower or "tax" in message_lower or "appointment" in message_lower:
            probability += 0.06
            weak_signals += 1
            identified_signs.append ("Impersonation of government or offical authorities")
            
        if "new number" in message_lower or "lost my phone" in message_lower:
            probability +=0.08
            strong_signals += 1
            identified_signs.append("Common family impersonation scam pattern detected")
            
        if "password" in message_lower or "account" in message_lower:
            probability +=0.04
            weak_signals += 1
            identified_signs.append("Security related warning used to create fear and urgency")
            
        if ("updated" in message_lower or "successfully" in message_lower) and strong_signals ==0:
            probability *= 0.7
            
        if "confirm" in message_lower and "details" in message_lower:
            probability += 0.15
            
        if len(message_lower.split()) <= 5 and strong_signals ==0:
            probability *= 0.6
            
        if weak_signals >= 2 and strong_signals == 0:
            probability += 0.1
            
        if strong_signals >= 2:
            probability += 0.15
            
        if strong_signals >= 3:
            probability += 0.35
        
            
        if strong_signals ==0 and weak_signals <=1:
            probability *= 0.6
            
        probability = max(0.01, min(probability,0.90))
        
        probability_percent = round(probability * 100, 2)
        angle =(probability_percent / 100 * 180) - 90
        
        print("Probability:", probability_percent)
        print("Angle:", angle)
    
        if probability > 0.85:
            result_text = "Highly Fraudulent – Strong Smishing Attempt Indicators"
            color = "red"
        elif probability > 0.70:
            result_text = "Likely Fraudulent – Suspicious Activity Detected"
            color = "orange"
        elif probability > 0.50:
            result_text = "Possibly Fraudulent – Potential Fraud Indicators"
            color = "#FFD700"
        elif probability > 0.30:
            result_text = "Low Risk – Low Fraud Probability Detected"
            color = "lightgreen"
        else:
            result_text = "Not Fraudulent – No Fraud Signals Detected"
            color = "darkgreen"
            
        
        if identified_signs:
            explanation = "This message is flagged due to: " + ", ".join(identified_signs)
        elif probability > 0.3:
            explanation = "This message contains minor suspicious patterns but is not a strong indication of fraud."
        else:
            explanation = "This message appears consistent with normal communication patterns and shows no signs of fraud."
            
            
        if probability >0.65:
            advice_actions.append("DO NOT CLICK ON ANY LINKS")
            advice_actions.append("BLOCK THE SENDER")
            advice_actions.append("REPORT IMMEDIATELY")

        elif probability >0.35:
            advice_actions.append("DO NOT CLICK ON ANY LINKS")
            advice_actions.append("VERIFY THROUGH OFFICIAL WEBSITE")
            advice_actions.append("TAKE CAUTION")
    
        else:
            advice_actions.append("NO IMMEDIATE ACTION REQUIRED")
            advice_actions.append("REMAIN CAUTIOUS OF UNEXPECTED MESSAGES")
            advice_actions.append("LIKELY TO BE SAFE")
             
    return render_template(
        "detector.html",
        result=result_text,
        color=color,
        angle=angle,
        probability=probability_percent,
        identified=identified_signs,
        advice=advice_actions,
        triggers=trigger_words,
        explanation =explanation,
        message=message
    )
if __name__ =="__main__":
    app.run(host="0.0.0.0", port=10000)