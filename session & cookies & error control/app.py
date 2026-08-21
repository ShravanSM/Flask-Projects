from flask import Flask,request,render_template,session,redirect,url_for,flash,get_flashed_messages,make_response

app=Flask(__name__)
app.secret_key="My_secret_key"

@app.route('/login',methods=['GET','POST'])
def login():
    
    if request.method=='POST':
        username=request.form.get('username')
        password=request.form.get('password')
        
        if username == "admin" and password =='admin123':
            flash('login Successfully')
            session["username"]='admin'
            response = redirect(url_for('dashboard'))
            response.set_cookie('last_username',username)
            return response
        else:
            flash('Invalid Username or Password')
            return redirect(url_for('login'))
        
    last_username = request.cookies.get('last_username')
    return render_template('login.html',last_username=last_username)

@app.route('/dashboard')
def dashboard():    
    return render_template('dashboard.html') 

@app.route('/profile')
def profile():
    return render_template('profile.html')

@app.route('/logout')
def logout():
    session.pop('username',None)
    return redirect(url_for('login'))

@app.before_request
def check_test():
    if request.endpoint is None:
        return
    if request.endpoint == 'login' or  request.endpoint =='logout':
        return
    if 'username' not in session:
        return redirect(url_for('login'))

@app.errorhandler(404)
def invalidurl(error):
    return render_template('404.html'),404

@app.errorhandler(500)
def invalidinternalerror(error):
    return render_template('500.html'),500

if __name__=="__main__":
    app.run(debug=True)