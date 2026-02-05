document.addEventListener("DOMContentLoaded", function () {

    const form = document.getElementById("uploadForm");

    form.addEventListener("submit", function (e) {
        e.preventDefault();   // 🔥 THIS STOPS PAGE REFRESH

        const formData = new FormData(form);

        const loading = document.getElementById("loading");
        const resultSection = document.getElementById("resultSection");
        const errorSection = document.getElementById("errorSection");

        loading.classList.remove("d-none");
        resultSection.classList.add("d-none");
        errorSection.classList.add("d-none");

        fetch("/predict", {
            method: "POST",
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            loading.classList.add("d-none");

            if (data.error) {
                document.getElementById("errorMessage").innerText = data.error;
                errorSection.classList.remove("d-none");
            } else {
                document.getElementById("soilType").innerText = data.soil_type;
                document.getElementById("soilDesc").innerText = data.description;
                document.getElementById("soilCrops").innerText = data.crops;
                document.getElementById("soilDistricts").innerText = data.districts;

                resultSection.classList.remove("d-none");
            }
        })
        .catch(err => {
            loading.classList.add("d-none");
            document.getElementById("errorMessage").innerText = "Server error";
            errorSection.classList.remove("d-none");
            console.error(err);
        });
    });
});
