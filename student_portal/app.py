from flask import Flask,render_template,request,redirect,url_for

app=Flask(__name__)

student_list=[]

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/register',methods=['GET','POST'])
def register_student():
    errors = []
    name = ""
    email = ""
    age = ""
    gender = ""
    course = []
    if request.method=='POST':
        form_data=request.form.to_dict()
        name = request.form.get('name')
        if not name:
            errors.append("name is missing OR empty")
        email = request.form.get('email')
        if not email:
                errors.append("Email is missing OR empty")
        age = (request.form.get('age'))
        if not age:
            errors.append("Age is missing OR empty")
        elif int(age)<18:
            errors.append("Age must be at least 18")
        else:
            age = int(age)
        gender = request.form.get('gender')
        if not gender:
            errors.append('Gender is Required')
        course = request.form.getlist('course')
        if not course:
            errors.append('At least one course must be selected')
        if not errors:
            student={
                "name":name,
                "email":email,
                "age":age,
                "gender":gender,
                "course":course
            }
            student_list.append(student)
            return redirect(url_for('students'))
    return render_template('register.html',errors=errors,name=name,email=email,age=age,gender=gender,course=course)

@app.route('/students')
def students():
    return render_template('students.html',students=student_list)

@app.route('/about')
def about():
    return render_template('about.html')

if __name__=="__main__":
    app.run(debug=True)