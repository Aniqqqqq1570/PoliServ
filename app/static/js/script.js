
document.addEventListener("DOMContentLoaded", function () {

    // Menu navigasi untuk tampilan mobile
    const menuButton = document.getElementById("mobileMenuButton");
    const navMenu = document.getElementById("navMenu");

    if (menuButton && navMenu) {
        menuButton.addEventListener("click", function () {
            navMenu.classList.toggle("show");
        });
    }

    // Pengaturan pilihan layanan pengajuan
    const pilihanLayanan = document.querySelectorAll(
        'input[name="jenis_layanan"]'
    );

    const pilihanSim = document.getElementById("pilihanSim");
    const pilihanKendaraan = document.getElementById("pilihanKendaraan");

    const selectSim = document.getElementById("id_sim");
    const selectKendaraan = document.getElementById("id_kendaraan");

    const ringkasanLayanan = document.getElementById("ringkasanLayanan");
    const ringkasanBiaya = document.getElementById("ringkasanBiaya");

    function ubahLayanan() {

        const layananTerpilih = document.querySelector(
            'input[name="jenis_layanan"]:checked'
        );

        if (!layananTerpilih || !pilihanSim || !pilihanKendaraan) {
            return;
        }

        const layanan = layananTerpilih.value;

        if (layanan === "Perpanjangan SIM") {

            pilihanSim.style.display = "block";
            pilihanKendaraan.style.display = "none";

            selectSim.disabled = false;
            selectSim.required = true;

            selectKendaraan.disabled = true;
            selectKendaraan.required = false;
            selectKendaraan.value = "";

            ringkasanLayanan.textContent = "Perpanjangan SIM";
            ringkasanBiaya.textContent = "Rp150.000";

        } else {

            pilihanSim.style.display = "none";
            pilihanKendaraan.style.display = "block";

            selectSim.disabled = true;
            selectSim.required = false;
            selectSim.value = "";

            selectKendaraan.disabled = false;
            selectKendaraan.required = true;

            ringkasanLayanan.textContent = "Pengesahan STNK";
            ringkasanBiaya.textContent = "Rp100.000";

        }
    }

    pilihanLayanan.forEach(function (radio) {
        radio.addEventListener("change", ubahLayanan);
    });

    // Atur pilihan awal saat halaman dibuka
    if (pilihanLayanan.length > 0) {
        ubahLayanan();
    }

});


/* ==============================
   FILTER DAN PENCARIAN PENGGUNA
============================== */

document.addEventListener("DOMContentLoaded", function () {
    const searchUser = document.getElementById("searchUser");
    const filterRole = document.getElementById("filterRole");
    const filterStatus = document.getElementById("filterStatus");
    const jumlahUser = document.getElementById("jumlahUser");
    const noSearchResult = document.getElementById("noSearchResult");

    if (searchUser && filterRole && filterStatus && jumlahUser) {
        function filterUsers() {
            const keyword = searchUser.value.toLowerCase().trim();
            const role = filterRole.value.toLowerCase();
            const status = filterStatus.value.toLowerCase();

            const rows = document.querySelectorAll(".user-row");
            let jumlah = 0;

            rows.forEach(function (row) {
                const searchData = row.dataset.search;
                const userRole = row.dataset.role;
                const userStatus = row.dataset.status;

                const cocokSearch = searchData.includes(keyword);
                const cocokRole = role === "" || userRole === role;
                const cocokStatus = status === "" || userStatus === status;

                if (cocokSearch && cocokRole && cocokStatus) {
                    row.style.display = "";
                    jumlah++;
                } else {
                    row.style.display = "none";
                }
            });

            jumlahUser.textContent = jumlah;

            if (noSearchResult) {
                noSearchResult.style.display =
                    jumlah === 0 && rows.length > 0 ? "" : "none";
            }
        }

        searchUser.addEventListener("input", filterUsers);
        filterRole.addEventListener("change", filterUsers);
        filterStatus.addEventListener("change", filterUsers);
    }

    // Konfirmasi sebelum menghapus pengguna
    document.querySelectorAll(".confirm-delete").forEach(function (form) {
        form.addEventListener("submit", function (event) {
            const yakin = confirm("Yakin ingin menghapus pengguna ini?");

            if (!yakin) {
                event.preventDefault();
            }
        });
    });
});
