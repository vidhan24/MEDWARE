# seed_doctors.py
from django.apps import apps
from django.contrib.auth import get_user_model

User = get_user_model()
DoctorProfile = apps.get_model("accounts", "DoctorProfile")

values = [
    # Family Medicine
    ("Dr. Amit Sharma", "Family Medicine", "male", 15, "Delhi", "9876543210"),
    ("Dr. Priya Verma", "Family Medicine", "female", 12, "Lucknow", "8765432109"),
    ("Dr. Rohan Gupta", "Family Medicine", "male", 10, "Kanpur", "7654321098"),
    ("Dr. Neha Singh", "Family Medicine", "female", 8, "Varanasi", "6543210987"),

    # Internal Medicine
    ("Dr. Rajiv Mehta", "Internal Medicine", "male", 20, "Delhi", "9123456780"),
    ("Dr. Anjali Kapoor", "Internal Medicine", "female", 18, "Noida", "9234567810"),
    ("Dr. Arjun Yadav", "Internal Medicine", "male", 22, "Ghaziabad", "9345678901"),
    ("Dr. Pooja Bansal", "Internal Medicine", "female", 16, "Gurgaon", "9456789012"),

    # Pediatrician
    ("Dr. Karan Malhotra", "Pediatrician", "male", 18, "Delhi", "9567890123"),
    ("Dr. Sneha Tiwari", "Pediatrician", "female", 15, "Lucknow", "9678901234"),
    ("Dr. Vivek Khanna", "Pediatrician", "male", 10, "Kanpur", "9789012345"),
    ("Dr. Ritu Chawla", "Pediatrician", "female", 12, "Varanasi", "9890123456"),

    # Gynecologist
    ("Dr. Kavita Agarwal", "Gynecologist", "female", 25, "Delhi", "9012345678"),
    ("Dr. Manish Sinha", "Gynecologist", "male", 22, "Noida", "9123456789"),
    ("Dr. Shalini Saxena", "Gynecologist", "female", 20, "Ghaziabad", "9234567890"),
    ("Dr. Deepak Choudhary", "Gynecologist", "male", 18, "Lucknow", "9345678901"),

    # Cardiologist
    ("Dr. Sanjay Kapoor", "Cardiologist", "male", 22, "Delhi", "9456789012"),
    ("Dr. Nisha Mishra", "Cardiologist", "female", 20, "Noida", "9567890123"),
    ("Dr. Ashok Jain", "Cardiologist", "male", 18, "Gurgaon", "9678901234"),
    ("Dr. Meena Rathi", "Cardiologist", "female", 16, "Lucknow", "9789012345"),

    # Gastroenterologist
    ("Dr. Suresh Pandey", "Gastroenterologist", "male", 20, "Delhi", "9890123456"),
    ("Dr. Meera Kaur", "Gastroenterologist", "female", 18, "Noida", "9012345671"),
    ("Dr. Ajay Chauhan", "Gastroenterologist", "male", 16, "Kanpur", "9123456782"),
    ("Dr. Alka Srivastava", "Gastroenterologist", "female", 14, "Varanasi", "9234567893"),

    # Pulmonologist
    ("Dr. Harish Tyagi", "Pulmonologist", "male", 20, "Delhi", "9345678904"),
    ("Dr. Radhika Sinha", "Pulmonologist", "female", 18, "Lucknow", "9456789015"),
    ("Dr. Pankaj Saxena", "Pulmonologist", "male", 16, "Gurgaon", "9567890126"),
    ("Dr. Swati Agarwal", "Pulmonologist", "female", 14, "Noida", "9678901237"),

    # Infectious Disease
    ("Dr. Sunil Bhatnagar", "Infectious Disease", "male", 18, "Delhi", "9789012348"),
    ("Dr. Anamika Tripathi", "Infectious Disease", "female", 16, "Varanasi", "9890123459"),
    ("Dr. Mohit Agarwal", "Infectious Disease", "male", 14, "Lucknow", "9012345680"),
    ("Dr. Divya Saxena", "Infectious Disease", "female", 12, "Ghaziabad", "9123456781"),

    # Nephrologist
    ("Dr. Rakesh Gupta", "Nephrologist", "male", 22, "Delhi", "9234567892"),
    ("Dr. Snehalata Joshi", "Nephrologist", "female", 20, "Noida", "9345678903"),
    ("Dr. Nitin Sharma", "Nephrologist", "male", 18, "Ghaziabad", "9456789014"),
    ("Dr. Kavya Singh", "Nephrologist", "female", 16, "Lucknow", "9567890125"),

    # Endocrinologist
    ("Dr. Vinod Saxena", "Endocrinologist", "male", 20, "Delhi", "9678901236"),
    ("Dr. Shweta Khurana", "Endocrinologist", "female", 18, "Lucknow", "9789012347"),
    ("Dr. Abhishek Jain", "Endocrinologist", "male", 16, "Gurgaon", "9890123458"),
    ("Dr. Poonam Yadav", "Endocrinologist", "female", 14, "Noida", "9012345689"),

    # Ophthalmologist
    ("Dr. Manoj Prasad", "Ophthalmologist", "male", 18, "Delhi", "9123456783"),
    ("Dr. Richa Verma", "Ophthalmologist", "female", 16, "Noida", "9234567894"),
    ("Dr. Gaurav Mishra", "Ophthalmologist", "male", 14, "Kanpur", "9345678905"),
    ("Dr. Aditi Kapoor", "Ophthalmologist", "female", 12, "Varanasi", "9456789016"),

    # Otolaryngologist
    ("Dr. Sandeep Yadav", "Otolaryngologist", "male", 25, "Delhi", "9567890127"),
    ("Dr. Anjali Saxena", "Otolaryngologist", "female", 22, "Lucknow", "9678901238"),
    ("Dr. Pradeep Malhotra", "Otolaryngologist", "male", 20, "Ghaziabad", "9789012349"),
    ("Dr. Nisha Bhatia", "Otolaryngologist", "female", 18, "Gurgaon", "9890123460"),

    # Dermatologist
    ("Dr. Rahul Bansal", "Dermatologist", "male", 20, "Delhi", "9012345691"),
    ("Dr. Shruti Agarwal", "Dermatologist", "female", 18, "Noida", "9123456784"),
    ("Dr. Ashish Mittal", "Dermatologist", "male", 16, "Varanasi", "9234567895"),
    ("Dr. Meenal Kapoor", "Dermatologist", "female", 14, "Lucknow", "9345678906"),

    # Psychiatrist
    ("Dr. Nikhil Sharma", "Psychiatrist", "male", 18, "Delhi", "9456789017"),
    ("Dr. Sonali Gupta", "Psychiatrist", "female", 16, "Lucknow", "9567890128"),
    ("Dr. Devendra Khanna", "Psychiatrist", "male", 14, "Kanpur", "9678901239"),
    ("Dr. Preeti Chauhan", "Psychiatrist", "female", 12, "Noida", "9789012350"),

    # Neurologist
    ("Dr. Vikram Arora", "Neurologist", "male", 25, "Delhi", "9890123461"),
    ("Dr. Ananya Pathak", "Neurologist", "female", 22, "Noida", "9012345692"),
    ("Dr. Harshit Bhatia", "Neurologist", "male", 20, "Ghaziabad", "9123456785"),
    ("Dr. Radhika Kohli", "Neurologist", "female", 18, "Lucknow", "9234567896"),

    # Radiologist
    ("Dr. Manish Verma", "Radiologist", "male", 20, "Delhi", "9345678907"),
    ("Dr. Pooja Malhotra", "Radiologist", "female", 18, "Noida", "9456789018"),
    ("Dr. Saurabh Gupta", "Radiologist", "male", 16, "Kanpur", "9567890129"),
    ("Dr. Anu Srivastava", "Radiologist", "female", 14, "Varanasi", "9678901240"),

    # Anesthesiologist
    ("Dr. Sameer Saxena", "Anesthesiologist", "male", 18, "Delhi", "9789012351"),
    ("Dr. Kirti Bansal", "Anesthesiologist", "female", 16, "Varanasi", "9890123462"),
    ("Dr. Rajesh Yadav", "Anesthesiologist", "male", 14, "Gurgaon", "9012345693"),
    ("Dr. Shalini Mehta", "Anesthesiologist", "female", 12, "Lucknow", "9123456786"),

    # Surgeon
    ("Dr. Alok Pandey", "Surgeon", "male", 25, "Delhi", "9234567897"),
    ("Dr. Meenal Kapoor", "Surgeon", "female", 22, "Noida", "9345678908"),
    ("Dr. Rakesh Chawla", "Surgeon", "male", 20, "Lucknow", "9456789019"),
    ("Dr. Priya Saxena", "Surgeon", "female", 18, "Ghaziabad", "9567890130"),

    # Physician Executive
    ("Dr. Sanjeev Gupta", "Physician Executive", "male", 20, "Delhi", "9678901241"),
    ("Dr. Aarti Verma", "Physician Executive", "female", 18, "Gurgaon", "9789012352"),
    ("Dr. Rohit Mehra", "Physician Executive", "male", 16, "Kanpur", "9890123463"),
    ("Dr. Neelam Agarwal", "Physician Executive", "female", 14, "Varanasi", "9012345694"),
]

created = 0
for name, speciality, sex, exp, addr, mobile in values:
    uname = name.replace(" ", "_").lower()
    email = f"{uname}@example.com"

    # create or get user
    user, _ = User.objects.get_or_create(
        username=uname,
        defaults={"email": email}
    )
    if not user.has_usable_password():
        user.set_password("pass123")
        user.save()

    # map DoctorProfile fields dynamically
    kwargs = {}
    fields = [f.name for f in DoctorProfile._meta.get_fields()]
    if "user" in fields:
        kwargs["user"] = user
    if "name" in fields:
        kwargs["name"] = name
    if "speciality" in fields:
        kwargs["speciality"] = speciality
    elif "specialization" in fields:
        kwargs["specialization"] = speciality
    if "sex" in fields:
        kwargs["sex"] = sex
    if "experience" in fields:
        kwargs["experience"] = exp
    if "work_address" in fields:
        kwargs["work_address"] = addr
    if "mobile_no" in fields:
        kwargs["mobile_no"] = mobile
    if "is_active" in fields:
        kwargs["is_active"] = True

    DoctorProfile.objects.update_or_create(user=user, defaults=kwargs)
    created += 1

print(f"Inserted {created} doctors")
print("Total now:", DoctorProfile.objects.count())
