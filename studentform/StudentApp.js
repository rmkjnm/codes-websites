// Validation functions
function validateName(name) {
    return /^[a-zA-Z\s]+$/.test(name);
}

function validateDOB(dob) {
    const dobRegex = /^(\d{2})\/(\d{2})\/(\d{4})$/;
    if (!dobRegex.test(dob)) return false;

    const [day, month, year] = dob.split('/');
    const birthDate = new Date(year, month - 1, day);
    const today = new Date();
    return birthDate < today;  // Ensure the birth date is not in the future
}

function calculateAge(dob) {
    const [day, month, year] = dob.split('/');
    const birthDate = new Date(year, month - 1, day);
    const today = new Date();
    let age = today.getFullYear() - birthDate.getFullYear();
    const monthDiff = today.getMonth() - birthDate.getMonth();
    if (monthDiff < 0 || (monthDiff === 0 && today.getDate() < birthDate.getDate())) {
        age--;
    }
    return age;
}

function validateMobile(mobile) {
    return /^[1-9]\d{9}$/.test(mobile);
}

function validateEmail(email) {
    return /^[^@]+@[^@]+\.(com|in)$/.test(email);
}

// Event listeners for form fields
document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('studentForm');
    if (form) {
        const nameInput = document.getElementById('name');
        const dobInput = document.getElementById('dob');
        const ageInput = document.getElementById('age');
        const mobileInput = document.getElementById('mobile');
        const emailInput = document.getElementById('email');

        nameInput.addEventListener('focusout', () => {
            if (!validateName(nameInput.value)) {
                alert('Name should contain only alphabets and spaces');
                nameInput.style.border = '2px solid red';  // Highlight error
                nameInput.value = '';
            } else {
                nameInput.style.border = '';  // Clear any previous error
            }
        });

        dobInput.addEventListener('focusout', () => {
            if (!validateDOB(dobInput.value)) {
                alert('Date of Birth should be in dd/mm/yyyy format and a valid date');
                dobInput.style.border = '2px solid red';  // Highlight error
                dobInput.value = '';
            } else {
                dobInput.style.border = '';  // Clear any previous error
                ageInput.value = calculateAge(dobInput.value);
            }
        });

        mobileInput.addEventListener('focusout', () => {
            if (!validateMobile(mobileInput.value)) {
                alert('Mobile number should contain 10 digits and not start with 0');
                mobileInput.style.border = '2px solid red';  // Highlight error
                mobileInput.value = '';
            } else {
                mobileInput.style.border = '';  // Clear any previous error
            }
        });

        emailInput.addEventListener('focusout', () => {
            if (!validateEmail(emailInput.value)) {
                alert('Email should contain @ and end with .com or .in');
                emailInput.style.border = '2px solid red';  // Highlight error
                emailInput.value = '';
            } else {
                emailInput.style.border = '';  // Clear any previous error
            }
        });

        form.addEventListener('submit', (e) => {
            e.preventDefault();
            const studentData = {
                name: nameInput.value,
                dob: dobInput.value,
                age: ageInput.value,
                mobile: mobileInput.value,
                email: emailInput.value
            };
            document.cookie = `studentData=${encodeURIComponent(JSON.stringify(studentData))}; path=/; max-age=3600;`;  // Set a cookie expiry of 1 hour
            document.getElementById('applicationSection').style.display = 'none';
            document.getElementById('retrieveSection').style.display = 'block';
        });
    }
});

// Function to retrieve cookie data
function retrieveCookie() {
    const mobileNumber = document.getElementById('retrieveMobile').value;
    const cookies = document.cookie.split(';');
    for (let cookie of cookies) {
        const [name, value] = cookie.trim().split('=');
        if (name === 'studentData') {
            const studentData = JSON.parse(decodeURIComponent(value));
            if (studentData.mobile === mobileNumber) {
                alert(`Name: ${studentData.name}\nDate of Birth: ${studentData.dob}\nAge: ${studentData.age}\nMobile: ${studentData.mobile}\nEmail: ${studentData.email}`);
                return;
            }
        }
    }
    alert('No data found for the given mobile number');
}
