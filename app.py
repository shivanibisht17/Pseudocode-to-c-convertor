from flask import Flask, render_template, request, flash, redirect, url_for
from compiler import compile_to_c
from compiler.lexer import Lexer

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # Required for flash messages

@app.route('/')
def welcome():
    return render_template('welcome.html')

@app.route('/convert', methods=['GET', 'POST'])
def convert():
    pseudocode = ''
    c_code = ''
    
    if request.method == 'POST':
        pseudocode = request.form.get('pseudocode', '')
        if pseudocode:
            try:
                c_code = compile_to_c(pseudocode)
                flash('Code converted successfully!', 'success')
            except Exception as e:
                flash(f'Error: {str(e)}', 'error')
        else:
            flash('Please enter some pseudocode', 'error')
    
    return render_template('index.html', pseudocode=pseudocode, c_code=c_code)

if __name__ == '__main__':
    app.run(debug=True)
