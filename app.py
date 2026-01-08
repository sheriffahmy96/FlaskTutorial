from flask import Flask, render_template, request, redirect
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime 
# import smtplib

app = Flask(__name__)
subscribers = []

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///sherif.db'
db = SQLAlchemy(app) # Initialize the database
class Friends(db.Model): # Create database model
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    date_created = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self): # Create a function to return a string when we add something
        return '<Name %r>' % self.id

@app.route('/delete/<int:id>')
def delete(id):
    friend_to_delete = Friends.query.get_or_404(id)
    try:
        db.session.delete(friend_to_delete)
        db.session.commit()
        return redirect('/friends')
    except:
        return "There was an error deleting your friend..."
  
@app.route('/update/<int:id>', methods=["POST", "GET"]) # in '/update/<int:id>, we pass in the id of the friend (or the POST)
def update(id):
    friend_to_update = Friends.query.get_or_404(id)

    if request.method == "POST":
        friend_to_update.name = request.form['name']
        try:
            db.session.commit()
            return redirect('/friends')
        except:
            return "There was an error updating your friend..."
    else:
        return render_template('update.html', friend_to_update=friend_to_update)

@app.route('/friends', methods=["POST", "GET"])
def friends():
    title = "My Friend List"
    if request.method == "POST":
        friend_name = request.form['name']
        new_friend = Friends(name=friend_name)

        try: # Push to database
            db.session.add(new_friend) # start database session & add new_friend
            db.session.commit() # anytime you're using databases, you have to add the thing then commit the thing (2-step process)
            return redirect('/friends') # use imported redirect module to redirect to friends page
        except:
            return "There was an error adding your friend..."

    else:
        friends = Friends.query.order_by(Friends.date_created)
        return render_template("friends.html", title=title, friends=friends)

@app.route('/') 
def index():
    title = "Sherif Fahmy's Portfolio"
    return render_template("index.html", title=title) 

@app.route('/about')
def about():
    title = "About Sherif Fahmy"
    names = ["Sherif", "Mohamed", "Gehan", "Omar", "Lina"]
    return render_template("about.html", names=names, title=title)

@app.route('/subscribe')
def subscribe():
    title = "Subscribe To My Email Newsletter"
    return render_template("subscribe.html", title=title) 

# When we just call a website, we use a GET request, but here, we are using a POST request. We must pass the POST method as a 
# parameter in the app.route, unlike the other app.routes which inherently use the GET request.
@app.route('/form', methods=["POST"]) 
def form():
    # In form.html, we have 3 input boxes, so we create 3 variables here below to save the information we POST.
    first_name = request.form.get("first_name")
    last_name = request.form.get("last_name")
    email = request.form.get("email")
    # The 3 variables above temporarily store the information we POST from the subscribe.html page. 
    # If we have a database, we'd persist this data there instead of just passing it to the template. 
    # Typical request–response architecture where client submits data, server processes it, then returns a rendered view.

    # BELOW COMMENTS IS TO ACCESS SMTP & ALLOW SERVER TO LOGIN TO MY EMAIL & SEND RECEIVERS EMAIL CONFIRMING THEIR SUBSCRIPTION
    # message = "You subscribed to my Email Newsletter!"
    # server = smtplib.SMTP('smtp.gmail.com', 587)
    # server.starttls()
    # server.login("sherif96fahmy@gmail.com", "PASSWORD")
    # server.sendmail("sherif96fahmy@gmail.com", email, message)

    if not first_name or not last_name or not email:
        error_statement = "All Form Fields Are Required!"
        return render_template("subscribe.html", 
                               error_statement=error_statement,
                               first_name=first_name,
                               last_name=last_name,
                               email=email)
    title = "Thank You!"
    subscribers.append(f"{ first_name } { last_name } || { email }") # Without a  database, subscribers list will die if web server dies
    return render_template("form.html", title=title, subscribers=subscribers) 