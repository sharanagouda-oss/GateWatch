
const API = "http://127.0.0.1:8000";
let token = sessionStorage.getItem("gatewatch_token");
let currentUser = null;

function show(id) {
  ["loginPanel","registerPanel","dashboard"].forEach(x =>
    document.getElementById(x).classList.add("hidden"));
  document.getElementById(id).classList.remove("hidden");
}
function showRegister(){show("registerPanel")}
function showLogin(){show("loginPanel")}

async function request(path, options={}) {
  const headers = {...(options.headers || {})};
  if(token) headers.Authorization = `Bearer ${token}`;
  if(options.body && !(options.body instanceof FormData))
    headers["Content-Type"]="application/json";
  const response=await fetch(API+path,{...options,headers});
  const data=await response.json().catch(()=>({}));
  if(!response.ok) throw new Error(data.detail || "Request failed");
  return data;
}

async function login(){
  const body=new URLSearchParams();
  body.set("username",document.getElementById("username").value.trim());
  body.set("password",document.getElementById("password").value);
  try{
    const res=await fetch(API+"/api/auth/login",{
      method:"POST",
      headers:{"Content-Type":"application/x-www-form-urlencoded"},
      body
    });
    const data=await res.json();
    if(!res.ok) throw new Error(data.detail || "Login failed");
    token=data.access_token;
    sessionStorage.setItem("gatewatch_token",token);
    currentUser=data.user;
    await loadDashboard();
  }catch(e){document.getElementById("message").textContent=e.message}
}

async function registerResident(){
  const data={
    name:document.getElementById("rname").value.trim(),
    flat_number:document.getElementById("flat").value.trim(),
    phone_number:document.getElementById("phone").value.trim(),
    username:document.getElementById("ruser").value.trim(),
    password:document.getElementById("rpass").value
  };
  try{
    const result=await request("/api/residents/register",{
      method:"POST",body:JSON.stringify(data)
    });
    document.getElementById("registerMessage").textContent=result.message;
  }catch(e){
    document.getElementById("registerMessage").textContent=e.message;
  }
}

async function loadDashboard(){
  if(!currentUser) currentUser=await request("/api/auth/me");
  show("dashboard");
  document.getElementById("logout").classList.remove("hidden");
  document.getElementById("welcome").textContent=`Welcome, ${currentUser.username}`;
  const role=currentUser.role;
  document.getElementById("roleLabel").textContent=role.toUpperCase();

  ["adminPanel","residentPanel","securityPanel"].forEach(x=>
    document.getElementById(x).classList.add("hidden"));

  if(role==="admin"){
    document.getElementById("adminPanel").classList.remove("hidden");
    await loadAdmin();
  }else if(role==="resident"){
    document.getElementById("residentPanel").classList.remove("hidden");
    await loadResident();
  }else if(role==="security"){
    document.getElementById("securityPanel").classList.remove("hidden");
  }else{
    throw new Error("Unknown account role");
  }
}

async function loadAdmin(){
  const stats=await request("/api/admin/stats");
  document.getElementById("summary").textContent=
    `Pending residents: ${stats.pending_residents} | Approved residents: ${stats.approved_residents} | Pending vehicles: ${stats.pending_vehicles} | Approved vehicles: ${stats.approved_vehicles}`;

  const residents=await request("/api/admin/pending-residents");
  document.getElementById("pendingResidents").innerHTML=residents.length
    ? residents.map(r=>`<div class="item"><b>${escapeHtml(r.name)}</b> — ${escapeHtml(r.flat_number)}<br><small>${escapeHtml(r.phone_number)}</small><br>
      <button class="approve" onclick="decide('residents',${r.resident_id},'approved')">Approve</button>
      <button class="reject" onclick="decide('residents',${r.resident_id},'rejected')">Reject</button></div>`).join("")
    : "No pending residents.";

  const vehicles=await request("/api/admin/pending-vehicles");
  document.getElementById("pendingVehicles").innerHTML=vehicles.length
    ? vehicles.map(v=>`<div class="item"><b>${escapeHtml(v.registration_number)}</b> — ${escapeHtml(v.vehicle_type)}<br>
      Resident ID: ${v.resident_id}<br>
      <button class="approve" onclick="decide('vehicles',${v.vehicle_id},'approved')">Approve</button>
      <button class="reject" onclick="decide('vehicles',${v.vehicle_id},'rejected')">Reject</button></div>`).join("")
    : "No pending vehicles.";
}

async function decide(type,id,decision){
  let notes=null;
  if(decision==="rejected"){
    notes=prompt("Enter reason for rejection:");
    if(!notes || !notes.trim()) return alert("A rejection reason is required.");
  }
  try{
    await request(`/api/admin/${type}/${id}/decision`,{
      method:"POST",body:JSON.stringify({decision,notes})
    });
    await loadAdmin();
  }catch(e){alert(e.message)}
}

async function loadResident(){
  const status=await request("/api/residents/me/status");
  document.getElementById("residentStatus").textContent=
    `Status: ${status.verification_status.toUpperCase()}${status.verification_notes ? " — "+status.verification_notes : ""}`;
  const vehicles=await request("/api/vehicles/me");
  document.getElementById("myVehicles").innerHTML=vehicles.length
    ? vehicles.map(v=>`<div class="item">${escapeHtml(v.registration_number)} — ${escapeHtml(v.vehicle_type)} — ${escapeHtml(v.approval_status)}</div>`).join("")
    : "No vehicles registered yet.";
}

async function registerVehicle(){
  const data={
    registration_number:document.getElementById("plate").value.trim(),
    vehicle_type:document.getElementById("vtype").value.trim(),
    manufacturer:document.getElementById("manufacturer").value.trim()||null,
    model:document.getElementById("vmodel").value.trim()||null,
    colour:document.getElementById("colour").value.trim()||null
  };
  try{
    await request("/api/vehicles",{method:"POST",body:JSON.stringify(data)});
    document.getElementById("vehicleMessage").textContent="Vehicle submitted for admin approval.";
    await loadResident();
  }catch(e){document.getElementById("vehicleMessage").textContent=e.message}
}

async function lookupVehicle(){
  const plate=document.getElementById("lookupPlate").value.trim();
  try{
    const v=await request("/api/vehicles/plate/"+encodeURIComponent(plate));
    document.getElementById("lookupResult").textContent=
      `Approved vehicle: ${v.registration_number} (${v.vehicle_type})`;
  }catch(e){
    document.getElementById("lookupResult").textContent="No approved vehicle found. Follow visitor verification procedure.";
  }
}

function escapeHtml(value){
  return String(value??"").replace(/[&<>"']/g,c=>({
    "&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"
  })[c]);
}

function logout(){
  sessionStorage.removeItem("gatewatch_token");
  token=null;currentUser=null;
  document.getElementById("logout").classList.add("hidden");
  show("loginPanel");
}

async function start(){
  if(!token)return;
  try{await loadDashboard()}
  catch(e){logout()}
}
start();
