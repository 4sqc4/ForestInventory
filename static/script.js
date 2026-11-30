// Открывает форму для добавления новой записи.
function openAddModal() {
    const modal = document.getElementById("equipmentModal");
    const form = document.getElementById("equipmentForm");
    form.action = "/equipment/add";
    form.reset();
    document.getElementById("modalTitle").textContent = "Добавить оборудование";
    modal.classList.add("open");
}

// Открывает ту же форму, но заполняет её данными выбранного устройства.
function openEditModal(item) {
    const modal = document.getElementById("equipmentModal");
    const form = document.getElementById("equipmentForm");
    form.action = `/equipment/update/${item.id}`;
    form.elements["name"].value = item.name;
    form.elements["category"].value = item.category;
    form.elements["manufacturer"].value = item.manufacturer;
    form.elements["inventory_number"].value = item.inventory_number;
    form.elements["status"].value = item.status;
    document.getElementById("modalTitle").textContent = "Редактировать оборудование";
    modal.classList.add("open");
}

// Закрывает всплывающее окно.
function closeModal() {
    document.getElementById("equipmentModal").classList.remove("open");
}

// Фильтрует строки таблицы при вводе текста в поле поиска.
const searchInput = document.getElementById("equipmentSearch");
if (searchInput) {
    searchInput.addEventListener("input", function () {
        const query = this.value.toLowerCase();
        const rows = document.querySelectorAll("#equipmentTable tbody tr");

        rows.forEach(function (row) {
            const rowText = row.textContent.toLowerCase();
            row.style.display = rowText.includes(query) ? "" : "none";
        });
    });
}

// Закрывает окно, если пользователь нажал на затемнённую область.
const modalBackdrop = document.getElementById("equipmentModal");
if (modalBackdrop) {
    modalBackdrop.addEventListener("click", function (event) {
        if (event.target === modalBackdrop) {
            closeModal();
        }
    });
}
