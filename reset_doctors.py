from healthcare.models import User, Doctor

print('doctors before:', Doctor.objects.count(), 'users with doctor role:', User.objects.filter(role='doctor').count())
User.objects.filter(role='doctor').delete()
Doctor.objects.all().delete()

doctors = [
    ('mlavanya', 'M.Lavanya', 'Ophthalmologist', 'lav123', 'mlavanya@example.com'),
    ('kvarshini', 'K.Varshini', 'Gynecologist', 'varsh123', 'kvarshini@example.com'),
    ('sraja', 'S.Raja', 'Pulmonologist', 'raja123', 'sraja@example.com'),
    ('tmaaran', 'T.Maaran', 'Dermatologist', 'maaran123', 'tmaaran@example.com'),
    ('akeerthi', 'A.Keerthi', 'Physician', 'keerthi123', 'akeerthi@example.com'),
]

for username, fullname, specialization, password, email in doctors:
    first_name = fullname.split('.')[1] if '.' in fullname else fullname
    user = User.objects.create_user(
        username=username,
        password=password,
        email=email,
        role='doctor',
        first_name=first_name,
        last_name='',
    )
    Doctor.objects.create(
        user=user,
        name=fullname,
        specialization=specialization,
        email=email,
    )
    print('created', username)

print('done:', Doctor.objects.count(), User.objects.filter(role='doctor').count())
