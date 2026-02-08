const tabs = document.querySelectorAll(".tab");
const tabContents = document.querySelectorAll(".tab-content");

const form = document.getElementById("employee-form");
const statusEl = document.getElementById("form-status");
const employeeList = document.getElementById("employee-list");
const groupList = document.getElementById("group-list");

function setActiveTab(name) {
  tabs.forEach((tab) => {
    tab.classList.toggle("active", tab.dataset.tab === name);
  });
  tabContents.forEach((content) => {
    content.classList.toggle("active", content.id === `tab-${name}`);
  });
}

tabs.forEach((tab) => {
  tab.addEventListener("click", () => {
    setActiveTab(tab.dataset.tab);
  });
});

async function fetchEmployees() {
  const response = await fetch("/api/employees");
  const data = await response.json();
  return data.employees || [];
}

async function fetchGroups() {
  const response = await fetch("/api/groups");
  const data = await response.json();
  return data.groups || [];
}

function renderEmployees(employees) {
  if (!employees.length) {
    employeeList.innerHTML = "<p>No employees added yet.</p>";
    return;
  }

  employeeList.innerHTML = employees
    .map(
      (emp) => `
      <div class="card">
        <h3>${emp.name}</h3>
        <p>Emp ID: ${emp.emp_id}</p>
        <p>${emp.location}</p>
        <p>Lat ${emp.lat.toFixed(4)}, Lng ${emp.lng.toFixed(4)}</p>
      </div>
    `
    )
    .join("");
}

function renderGroups(groups) {
  if (!groups.length) {
    groupList.innerHTML = "<p>Add employees to generate groups.</p>";
    return;
  }

  groupList.innerHTML = groups
    .map(
      (group, index) => `
      <div class="group">
        <h3>Group ${index + 1}</h3>
        <ul>
          ${group
            .map(
              (emp) => `
              <li>
                <strong>${emp.name}</strong> (${emp.emp_id}) - ${emp.location}
                <div>Lat ${emp.lat.toFixed(4)}, Lng ${emp.lng.toFixed(4)}</div>
              </li>
            `
            )
            .join("")}
        </ul>
      </div>
    `
    )
    .join("");
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  statusEl.textContent = "Adding...";

  const payload = {
    name: form.name.value.trim(),
    emp_id: form.emp_id.value.trim(),
    location: form.location.value.trim(),
    lat: parseFloat(form.lat.value),
    lng: parseFloat(form.lng.value),
  };

  const response = await fetch("/api/employees", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });

  if (response.ok) {
    form.reset();
    statusEl.textContent = "Employee added.";
    const employees = await fetchEmployees();
    renderEmployees(employees);
  } else {
    const data = await response.json();
    statusEl.textContent = data.error || "Failed to add employee.";
  }
});

const refreshListBtn = document.getElementById("refresh-list");
const refreshGroupsBtn = document.getElementById("refresh-groups");

refreshListBtn.addEventListener("click", async () => {
  renderEmployees(await fetchEmployees());
});

refreshGroupsBtn.addEventListener("click", async () => {
  renderGroups(await fetchGroups());
});

(async function init() {
  renderEmployees(await fetchEmployees());
  renderGroups(await fetchGroups());
})();
