import json
import traceback

from django.contrib.auth.hashers import check_password, make_password
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt

from .models import StudentUser


@csrf_exempt
def register_view(request):
    if request.method == "GET":
        return JsonResponse({
            "status": "info",
            "message": "Registration API endpoint is active and online."
        })

    if request.method == "POST":
        try:
            data = json.loads(request.body)
            reg_num = data.get("registration_number")

            if StudentUser.objects.filter(reg_number=reg_num).exists():
                return JsonResponse(
                    {
                        "status": "error",
                        "message": "Registration number already exists",
                    },
                    status=400,
                )

            raw_date = data.get("date")
            formatted_date = raw_date.replace("/", "-") if raw_date else None

            StudentUser.objects.create(
                full_name=data.get("full_name"),
                reg_number=reg_num,
                email=data.get("email"),
                phone=data.get("phone_number"),
                password=make_password(data.get("password")),
                birth_date=formatted_date,
                gender=data.get("gender"),
            )
            return JsonResponse(
                {"status": "success", "message": "Registration successful"}
            )
        except Exception as e:
            traceback.print_exc()
            return JsonResponse({"status": "error", "message": str(e)}, status=400)
            
    return JsonResponse({"status": "error", "message": "Invalid method"}, status=405)


@csrf_exempt
def login_view(request):
    if request.method == "GET":
        return JsonResponse({
            "status": "info",
            "message": "Login API endpoint is active and online."
        })

    if request.method == "POST":
        try:
            data = json.loads(request.body)
            reg_num = data.get("reg_number")
            password = data.get("password")

            user = StudentUser.objects.get(reg_number=reg_num)
            if check_password(password, user.password):
                return JsonResponse(
                    {"status": "success", "message": f"Welcome back, {user.full_name}"}
                )
            else:
                return JsonResponse(
                    {"status": "error", "message": "Invalid password"}, status=401
                )
        except StudentUser.DoesNotExist:
            return JsonResponse(
                {"status": "error", "message": "User not found"}, status=404
            )
        except Exception as e:
            traceback.print_exc()
            return JsonResponse({"status": "error", "message": str(e)}, status=400)

    return JsonResponse({"status": "error", "message": "Invalid method"}, status=405)


def home_view(request):
    return HttpResponse("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Student Portal | Web & Mobile App</title>
        <style>
            body { 
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
                background: #87CEEB; 
                margin: 0; 
                padding: 20px; 
                display: flex; 
                justify-content: center; 
                align-items: center; 
                min-height: 100vh;
            }
            .container { 
                background: white; 
                width: 100%; 
                max-width: 450px; 
                padding: 30px; 
                border-radius: 12px; 
                box-shadow: 0 10px 25px rgba(0,0,0,0.15); 
            }
            h2 { text-align: center; color: #2c3e50; margin-bottom: 20px; }
            .form-group { margin-bottom: 15px; }
            label { display: block; margin-bottom: 5px; font-weight: bold; color: #333; }
            input, select { width: 100%; padding: 10px; border: 1px solid #ccc; border-radius: 5px; box-sizing: border-box; }
            .btn { width: 100%; background: #007BFF; color: white; border: none; padding: 12px; border-radius: 5px; font-size: 16px; font-weight: bold; cursor: pointer; margin-top: 10px; }
            .btn:hover { background: #0056b3; }
            .toggle { text-align: center; margin-top: 15px; color: #007BFF; cursor: pointer; text-decoration: underline; font-weight: 500; }
            .message { margin-top: 15px; padding: 10px; border-radius: 5px; text-align: center; display: none; font-weight: bold; }
            .success { background: #d4edda; color: #155724; }
            .error { background: #f8d7da; color: #721c24; }
        </style>
    </head>
    <body>
        <!-- Registration Card -->
        <div class="container" id="regCard">
            <h2>Student Registration Portal</h2>
            <div class="form-group"><label>Full Name</label><input type="text" id="regName" placeholder="Full Name"></div>
            <div class="form-group"><label>Registration Number</label><input type="text" id="regNo" placeholder="IN13/00000/24"></div>
            <div class="form-group"><label>Email Address</label><input type="email" id="regEmail" placeholder="email@example.com"></div>
            <div class="form-group"><label>Phone Number</label><input type="text" id="regPhone" placeholder="0700000000"></div>
            <div class="form-group"><label>Password</label><input type="password" id="regPass" placeholder="Password"></div>
            <div class="form-group"><label>Birth Date</label><input type="date" id="regDate"></div>
            <div class="form-group">
                <label>Gender</label>
                <select id="regGender">
                    <option value="Male">Male</option>
                    <option value="Female">Female</option>
                </select>
            </div>
            <button class="btn" onclick="registerUser()">Register</button>
            <div id="regMsg" class="message"></div>
            <div class="toggle" onclick="toggleForms()">Already registered? Login here</div>
        </div>

        <!-- Login Card -->
        <div class="container" id="loginCard" style="display:none;">
            <h2>Student Portal Login</h2>
            <div class="form-group"><label>Registration Number</label><input type="text" id="loginRegNo" placeholder="IN13/00000/24"></div>
            <div class="form-group"><label>Password</label><input type="password" id="loginPass" placeholder="Password"></div>
            <button class="btn" onclick="loginUser()">Login</button>
            <div id="loginMsg" class="message"></div>
            <div class="toggle" onclick="toggleForms()">Don't have an account? Register</div>
        </div>

        <script>
            function toggleForms() {
                const reg = document.getElementById('regCard');
                const log = document.getElementById('loginCard');
                if (reg.style.display === 'none') {
                    reg.style.display = 'block';
                    log.style.display = 'none';
                } else {
                    reg.style.display = 'none';
                    log.style.display = 'block';
                }
            }

            async function registerUser() {
                const data = {
                    full_name: document.getElementById('regName').value,
                    registration_number: document.getElementById('regNo').value,
                    email: document.getElementById('regEmail').value,
                    phone_number: document.getElementById('regPhone').value,
                    password: document.getElementById('regPass').value,
                    date: document.getElementById('regDate').value,
                    gender: document.getElementById('regGender').value
                };
                const msg = document.getElementById('regMsg');
                try {
                    const res = await fetch('/api/register/', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify(data)
                    });
                    const json = await res.json();
                    msg.style.display = 'block';
                    if (res.ok) {
                        msg.className = 'message success';
                        msg.innerText = "Registration Successful! You can now login.";
                        setTimeout(toggleForms, 2000);
                    } else {
                        msg.className = 'message error';
                        msg.innerText = json.message || "Registration failed.";
                    }
                } catch (err) {
                    msg.style.display = 'block';
                    msg.className = 'message error';
                    msg.innerText = "Connection error.";
                }
            }

            async function loginUser() {
                const data = {
                    reg_number: document.getElementById('loginRegNo').value,
                    password: document.getElementById('loginPass').value
                };
                const msg = document.getElementById('loginMsg');
                try {
                    const res = await fetch('/api/login/', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify(data)
                    });
                    const json = await res.json();
                    msg.style.display = 'block';
                    if (res.ok) {
                        msg.className = 'message success';
                        msg.innerText = json.message || "Login Successful!";
                    } else {
                        msg.className = 'message error';
                        msg.innerText = json.message || "Invalid credentials.";
                    }
                } catch (err) {
                    msg.style.display = 'block';
                    msg.className = 'message error';
                    msg.innerText = "Connection error.";
                }
            }
        </script>
    </body>
    </html>
    """)