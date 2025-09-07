from django.core.exceptions import ValidationError
from rest_framework import serializers
from django.contrib.auth import get_user_model, authenticate
from .models import PatientProfile, DoctorProfile, SymptomsDiseases, Predicted_Diseases

UserModel = get_user_model()

class UserRegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserModel
        fields = ["id", "email", "username", "password"]
        extra_kwargs = {"password": {"write_only": True}}

    def create(self, validated_data):
        user_obj = UserModel.objects.create_user(
            email=validated_data["email"],
            password=validated_data["password"],
            username=validated_data.get("username", "")
        )
        return user_obj

class UserLoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def check_user(self, validated_data):
        user = authenticate(
            username=validated_data["email"],
            password=validated_data["password"]
        )
        if not user:
            raise ValidationError("Invalid email or password")
        return user

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserModel
        fields = ("id", "email", "username")

class PatientSerializer(serializers.ModelSerializer):
    class Meta:
        model = PatientProfile
        fields = "__all__"

    def create(self, validated_data):
        user = self.context["request"].user
        profile = PatientProfile.objects.create(user=user, **validated_data)
        return profile

    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance

class DoctorProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = DoctorProfile
        fields = "__all__"

class SymptomsDiseasesSerializer(serializers.ModelSerializer):
    class Meta:
        model = SymptomsDiseases
        fields = "__all__"

class PredictionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Predicted_Diseases
        fields = ("diseases", "diseases_prob", "consult_doctor")
