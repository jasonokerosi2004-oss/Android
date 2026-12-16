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
            "message": "Registration API endpoint is active and online. Send a POST request from the Android app with student data."
        })

    if request.method == "POST":
        try:
            # Parse incoming JSON body from Android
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

            # Normalize date format from YYYY/MM/DD to YYYY-MM-DD if needed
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
            "message": "Login API endpoint is active and online. Send a POST request from the Android app with credentials."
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
    return HttpResponse("<h1>Student Portal Backend API is Live & Running Successfully!</h1><p>Android App Backend is Connected to MySQL Database.</p>")