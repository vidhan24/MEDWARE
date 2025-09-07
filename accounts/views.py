from typing import List, Tuple
from django.db import connection, transaction
from django.shortcuts import render
from django.contrib.auth import get_user_model, login, logout
from django.http import JsonResponse, HttpRequest, HttpResponse

from rest_framework import permissions, status, generics
from rest_framework.authentication import SessionAuthentication
from rest_framework.views import APIView
from rest_framework.response import Response

from .serializers import (
    UserRegisterSerializer,
    UserLoginSerializer,
    UserSerializer,
    PatientSerializer,
    DoctorProfileSerializer,
)
from .validation import custom_validation, validate_email, validate_password
from .models import DoctorProfile, AppUser, PatientProfile

UserModel = get_user_model()


class UserRegister(APIView):
    permission_classes = (permissions.AllowAny,)

    def post(self, request: HttpRequest) -> Response:
        """
        Register a new user. Uses custom_validation(topic) before serializing.
        """
        clean_data = custom_validation(request.data)
        serializer = UserRegisterSerializer(data=clean_data)
        if serializer.is_valid(raise_exception=True):
            user = serializer.create(clean_data)
            if user:
                return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(status=status.HTTP_400_BAD_REQUEST)


class UserLogin(APIView):
    permission_classes = (permissions.AllowAny,)
    authentication_classes = (SessionAuthentication,)

    def post(self, request: HttpRequest) -> Response:
        """
        Login user using serializer (SessionAuthentication).
        Returns 400 when required fields are missing/invalid.
        """
        data = request.data

        # Use explicit validation to return a 400 rather than an AssertionError/500
        if not validate_email(data):
            return Response({"error": "Invalid or missing email"}, status=status.HTTP_400_BAD_REQUEST)
        if not validate_password(data):
            return Response({"error": "Invalid or missing password"}, status=status.HTTP_400_BAD_REQUEST)

        serializer = UserLoginSerializer(data=data)
        if serializer.is_valid(raise_exception=True):
            user = serializer.check_user(data)
            login(request, user)
            return Response(serializer.data, status=status.HTTP_200_OK)

        return Response(status=status.HTTP_400_BAD_REQUEST)


class UserLogout(APIView):
    permission_classes = (permissions.AllowAny,)
    authentication_classes = ()

    def post(self, request: HttpRequest) -> Response:
        logout(request)
        return Response(status=status.HTTP_200_OK)


class UserView(APIView):
    permission_classes = (permissions.IsAuthenticated,)
    authentication_classes = (SessionAuthentication,)

    def get(self, request: HttpRequest) -> Response:
        serializer = UserSerializer(request.user)
        return Response({"user": serializer.data}, status=status.HTTP_200_OK)


def check_email(request: HttpRequest) -> JsonResponse:
    """
    AJAX endpoint to check whether an email exists.
    GET param: ?email=...
    """
    email = request.GET.get("email")
    if not email:
        return JsonResponse({"error": "Email parameter is missing"}, status=400)

    email_exists = AppUser.objects.filter(email=email).exists()
    return JsonResponse({"email_exists": email_exists})


class PatientProfileView(APIView):
    permission_classes = (permissions.IsAuthenticated,)
    authentication_classes = (SessionAuthentication,)

    def get(self, request: HttpRequest) -> Response:
        try:
            profile = request.user.patientprofile
        except PatientProfile.DoesNotExist:
            return Response({"error": "User does not have a profile"}, status=status.HTTP_404_NOT_FOUND)

        serializer = PatientSerializer(profile)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def put(self, request: HttpRequest) -> Response:
        try:
            profile = request.user.patientprofile
        except PatientProfile.DoesNotExist:
            return Response({"error": "User does not have a profile"}, status=status.HTTP_404_NOT_FOUND)

        serializer = PatientSerializer(profile, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DoctorProfileListAPIView(generics.ListAPIView):
    """
    GET /.../doctors/<speciality>/
    If speciality == "All" -> return all doctors (random order) limited to 12.
    Otherwise filter by speciality (case-insensitive).
    """
    serializer_class = DoctorProfileSerializer

    def get_queryset(self):
        speciality = self.kwargs.get("sp", "")
        if speciality == "All":
            queryset = DoctorProfile.objects.all()
        else:
            queryset = DoctorProfile.objects.filter(speciality__iexact=speciality)
        return queryset.order_by("?")[:12]


def _doctor_tuple_to_values(t: Tuple) -> Tuple:
    """Ensure tuple length and ordering for DB insert (internal helper)."""
    return t  # values are already in proper order in insert_data list below


def insert_data(request):
    """
    Insert a fixed list of doctor profiles into the DB using bulk_create.
    Intended as a one-time dev helper — protect or remove in production.
    """
    doctors = [
        # Family Medicine
        DoctorProfile(name="Dr. Amit Sharma", speciality="Family Medicine", sex="male", experience=15, work_address="Delhi", mobile_no="9876543210", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Priya Verma", speciality="Family Medicine", sex="female", experience=12, work_address="Lucknow", mobile_no="8765432109", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Rohan Gupta", speciality="Family Medicine", sex="male", experience=10, work_address="Kanpur", mobile_no="7654321098", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Neha Singh", speciality="Family Medicine", sex="female", experience=8, work_address="Varanasi", mobile_no="6543210987", image_link="", profile_link=""),

        # Internal Medicine
        DoctorProfile(name="Dr. Rajiv Mehta", speciality="Internal Medicine", sex="male", experience=20, work_address="Delhi", mobile_no="9123456780", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Anjali Kapoor", speciality="Internal Medicine", sex="female", experience=18, work_address="Noida", mobile_no="9234567810", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Arjun Yadav", speciality="Internal Medicine", sex="male", experience=22, work_address="Ghaziabad", mobile_no="9345678901", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Pooja Bansal", speciality="Internal Medicine", sex="female", experience=16, work_address="Gurgaon", mobile_no="9456789012", image_link="", profile_link=""),

        # Pediatrician
        DoctorProfile(name="Dr. Karan Malhotra", speciality="Pediatrician", sex="male", experience=18, work_address="Delhi", mobile_no="9567890123", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Sneha Tiwari", speciality="Pediatrician", sex="female", experience=15, work_address="Lucknow", mobile_no="9678901234", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Vivek Khanna", speciality="Pediatrician", sex="male", experience=10, work_address="Kanpur", mobile_no="9789012345", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Ritu Chawla", speciality="Pediatrician", sex="female", experience=12, work_address="Varanasi", mobile_no="9890123456", image_link="", profile_link=""),

        # Gynecologist
        DoctorProfile(name="Dr. Kavita Agarwal", speciality="Gynecologist", sex="female", experience=25, work_address="Delhi", mobile_no="9012345678", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Manish Sinha", speciality="Gynecologist", sex="male", experience=22, work_address="Noida", mobile_no="9123456789", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Shalini Saxena", speciality="Gynecologist", sex="female", experience=20, work_address="Ghaziabad", mobile_no="9234567890", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Deepak Choudhary", speciality="Gynecologist", sex="male", experience=18, work_address="Lucknow", mobile_no="9345678901", image_link="", profile_link=""),

        # Cardiologist
        DoctorProfile(name="Dr. Sanjay Kapoor", speciality="Cardiologist", sex="male", experience=22, work_address="Delhi", mobile_no="9456789012", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Nisha Mishra", speciality="Cardiologist", sex="female", experience=20, work_address="Noida", mobile_no="9567890123", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Ashok Jain", speciality="Cardiologist", sex="male", experience=18, work_address="Gurgaon", mobile_no="9678901234", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Meena Rathi", speciality="Cardiologist", sex="female", experience=16, work_address="Lucknow", mobile_no="9789012345", image_link="", profile_link=""),

        # Gastroenterologist
        DoctorProfile(name="Dr. Suresh Pandey", speciality="Gastroenterologist", sex="male", experience=20, work_address="Delhi", mobile_no="9890123456", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Meera Kaur", speciality="Gastroenterologist", sex="female", experience=18, work_address="Noida", mobile_no="9012345671", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Ajay Chauhan", speciality="Gastroenterologist", sex="male", experience=16, work_address="Kanpur", mobile_no="9123456782", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Alka Srivastava", speciality="Gastroenterologist", sex="female", experience=14, work_address="Varanasi", mobile_no="9234567893", image_link="", profile_link=""),

        # Pulmonologist
        DoctorProfile(name="Dr. Harish Tyagi", speciality="Pulmonologist", sex="male", experience=20, work_address="Delhi", mobile_no="9345678904", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Radhika Sinha", speciality="Pulmonologist", sex="female", experience=18, work_address="Lucknow", mobile_no="9456789015", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Pankaj Saxena", speciality="Pulmonologist", sex="male", experience=16, work_address="Gurgaon", mobile_no="9567890126", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Swati Agarwal", speciality="Pulmonologist", sex="female", experience=14, work_address="Noida", mobile_no="9678901237", image_link="", profile_link=""),

        # Infectious Disease
        DoctorProfile(name="Dr. Sunil Bhatnagar", speciality="Infectious Disease", sex="male", experience=18, work_address="Delhi", mobile_no="9789012348", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Anamika Tripathi", speciality="Infectious Disease", sex="female", experience=16, work_address="Varanasi", mobile_no="9890123459", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Mohit Agarwal", speciality="Infectious Disease", sex="male", experience=14, work_address="Lucknow", mobile_no="9012345680", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Divya Saxena", speciality="Infectious Disease", sex="female", experience=12, work_address="Ghaziabad", mobile_no="9123456781", image_link="", profile_link=""),

        # Nephrologist
        DoctorProfile(name="Dr. Rakesh Gupta", speciality="Nephrologist", sex="male", experience=22, work_address="Delhi", mobile_no="9234567892", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Snehalata Joshi", speciality="Nephrologist", sex="female", experience=20, work_address="Noida", mobile_no="9345678903", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Nitin Sharma", speciality="Nephrologist", sex="male", experience=18, work_address="Ghaziabad", mobile_no="9456789014", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Kavya Singh", speciality="Nephrologist", sex="female", experience=16, work_address="Lucknow", mobile_no="9567890125", image_link="", profile_link=""),

        # Endocrinologist
        DoctorProfile(name="Dr. Vinod Saxena", speciality="Endocrinologist", sex="male", experience=20, work_address="Delhi", mobile_no="9678901236", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Shweta Khurana", speciality="Endocrinologist", sex="female", experience=18, work_address="Lucknow", mobile_no="9789012347", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Abhishek Jain", speciality="Endocrinologist", sex="male", experience=16, work_address="Gurgaon", mobile_no="9890123458", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Poonam Yadav", speciality="Endocrinologist", sex="female", experience=14, work_address="Noida", mobile_no="9012345689", image_link="", profile_link=""),

        # Ophthalmologist
        DoctorProfile(name="Dr. Manoj Prasad", speciality="Ophthalmologist", sex="male", experience=18, work_address="Delhi", mobile_no="9123456783", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Richa Verma", speciality="Ophthalmologist", sex="female", experience=16, work_address="Noida", mobile_no="9234567894", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Gaurav Mishra", speciality="Ophthalmologist", sex="male", experience=14, work_address="Kanpur", mobile_no="9345678905", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Aditi Kapoor", speciality="Ophthalmologist", sex="female", experience=12, work_address="Varanasi", mobile_no="9456789016", image_link="", profile_link=""),

        # Otolaryngologist
        DoctorProfile(name="Dr. Sandeep Yadav", speciality="Otolaryngologist", sex="male", experience=25, work_address="Delhi", mobile_no="9567890127", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Anjali Saxena", speciality="Otolaryngologist", sex="female", experience=22, work_address="Lucknow", mobile_no="9678901238", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Pradeep Malhotra", speciality="Otolaryngologist", sex="male", experience=20, work_address="Ghaziabad", mobile_no="9789012349", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Nisha Bhatia", speciality="Otolaryngologist", sex="female", experience=18, work_address="Gurgaon", mobile_no="9890123460", image_link="", profile_link=""),

        # Dermatologist
        DoctorProfile(name="Dr. Rahul Bansal", speciality="Dermatologist", sex="male", experience=20, work_address="Delhi", mobile_no="9012345691", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Shruti Agarwal", speciality="Dermatologist", sex="female", experience=18, work_address="Noida", mobile_no="9123456784", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Ashish Mittal", speciality="Dermatologist", sex="male", experience=16, work_address="Varanasi", mobile_no="9234567895", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Meenal Kapoor", speciality="Dermatologist", sex="female", experience=14, work_address="Lucknow", mobile_no="9345678906", image_link="", profile_link=""),

        # Psychiatrist
        DoctorProfile(name="Dr. Nikhil Sharma", speciality="Psychiatrist", sex="male", experience=18, work_address="Delhi", mobile_no="9456789017", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Sonali Gupta", speciality="Psychiatrist", sex="female", experience=16, work_address="Lucknow", mobile_no="9567890128", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Devendra Khanna", speciality="Psychiatrist", sex="male", experience=14, work_address="Kanpur", mobile_no="9678901239", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Preeti Chauhan", speciality="Psychiatrist", sex="female", experience=12, work_address="Noida", mobile_no="9789012350", image_link="", profile_link=""),

        # Neurologist
        DoctorProfile(name="Dr. Vikram Arora", speciality="Neurologist", sex="male", experience=25, work_address="Delhi", mobile_no="9890123461", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Ananya Pathak", speciality="Neurologist", sex="female", experience=22, work_address="Noida", mobile_no="9012345692", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Harshit Bhatia", speciality="Neurologist", sex="male", experience=20, work_address="Ghaziabad", mobile_no="9123456785", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Radhika Kohli", speciality="Neurologist", sex="female", experience=18, work_address="Lucknow", mobile_no="9234567896", image_link="", profile_link=""),

        # Radiologist
        DoctorProfile(name="Dr. Manish Verma", speciality="Radiologist", sex="male", experience=20, work_address="Delhi", mobile_no="9345678907", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Pooja Malhotra", speciality="Radiologist", sex="female", experience=18, work_address="Noida", mobile_no="9456789018", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Saurabh Gupta", speciality="Radiologist", sex="male", experience=16, work_address="Kanpur", mobile_no="9567890129", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Anu Srivastava", speciality="Radiologist", sex="female", experience=14, work_address="Varanasi", mobile_no="9678901240", image_link="", profile_link=""),

        # Anesthesiologist
        DoctorProfile(name="Dr. Sameer Saxena", speciality="Anesthesiologist", sex="male", experience=18, work_address="Delhi", mobile_no="9789012351", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Kirti Bansal", speciality="Anesthesiologist", sex="female", experience=16, work_address="Varanasi", mobile_no="9890123462", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Rajesh Yadav", speciality="Anesthesiologist", sex="male", experience=14, work_address="Gurgaon", mobile_no="9012345693", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Shalini Mehta", speciality="Anesthesiologist", sex="female", experience=12, work_address="Lucknow", mobile_no="9123456786", image_link="", profile_link=""),

        # Surgeon
        DoctorProfile(name="Dr. Alok Pandey", speciality="Surgeon", sex="male", experience=25, work_address="Delhi", mobile_no="9234567897", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Meenal Kapoor", speciality="Surgeon", sex="female", experience=22, work_address="Noida", mobile_no="9345678908", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Rakesh Chawla", speciality="Surgeon", sex="male", experience=20, work_address="Lucknow", mobile_no="9456789019", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Priya Saxena", speciality="Surgeon", sex="female", experience=18, work_address="Ghaziabad", mobile_no="9567890130", image_link="", profile_link=""),

        # Physician Executive
        DoctorProfile(name="Dr. Sanjeev Gupta", speciality="Physician Executive", sex="male", experience=20, work_address="Delhi", mobile_no="9678901241", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Aarti Verma", speciality="Physician Executive", sex="female", experience=18, work_address="Gurgaon", mobile_no="9789012352", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Rohit Mehra", speciality="Physician Executive", sex="male", experience=16, work_address="Kanpur", mobile_no="9890123463", image_link="", profile_link=""),
        DoctorProfile(name="Dr. Neelam Agarwal", speciality="Physician Executive", sex="female", experience=14, work_address="Varanasi", mobile_no="9012345694", image_link="", profile_link=""),
    ]

    with transaction.atomic():
        # Use bulk_create to insert efficiently
        DoctorProfile.objects.bulk_create(doctors)

    return render(request, "index.html")
def check_admin(request: HttpRequest) -> JsonResponse:
    """
    Check if the given email belongs to an admin/superuser.
    GET param: ?email=...
    """
    email = request.GET.get("email")
    if not email:
        return JsonResponse({"error": "Email parameter is missing"}, status=400)

    try:
        user = AppUser.objects.get(email=email)
        return JsonResponse({"email_exists": True, "is_superuser": user.is_superuser})
    except AppUser.DoesNotExist:
        return JsonResponse({"email_exists": False, "is_superuser": False})


def doctors_page(request: HttpRequest) -> HttpResponse:
    """
    Render a doctors listing page (template: doctors_list.html).
    """
    doctors = DoctorProfile.objects.all().order_by("-id")
    return render(request, "doctors_list.html", {"doctors": doctors})
