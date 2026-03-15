function checkPassword(){

let password = document.getElementById("password").value;
let strength = document.getElementById("strength");

if(password.length < 6){

strength.innerHTML="Weak Password";
strength.style.color="red";

}

else if(password.match(/[A-Z]/) && password.match(/[0-9]/) && password.length>=8){

strength.innerHTML="Strong Password";
strength.style.color="lime";

}

else{

strength.innerHTML="Medium Password";
strength.style.color="orange";

}

}


function confirmPassword(){

let pass = document.getElementById("password").value;
let confirm = document.getElementById("confirm").value;
let msg = document.getElementById("match");

if(pass !== confirm){

msg.innerHTML="Passwords do not match";
msg.style.color="red";

}

else{

msg.innerHTML="Passwords match";
msg.style.color="lime";

}

}