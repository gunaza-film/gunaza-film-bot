const tg = window.Telegram?.WebApp || { expand: () => {}, showAlert: (msg, cb) => { alert(msg); if(cb) cb(); }, close: () => {}, initDataUnsafe: {} };
tg.expand();

const BACKEND_URL = "https://tuition-maritime-hopes-somerset.trycloudflare.com";

const catalog = [
    {
        id: "wedding",
        name: "1. ናይ መርዓ ፓኬጅ",
        isRental: false,
        packages: [
            { title: "Standard Package", price: 30000, features: ["መርዓ መዓልቲ ጥራይ", "1 ፎቶ + 1 ቪድዮ ካሜራ", "1 ንእሽቶ ኣልቡም (20x60)", "1 ፍሬም (30x45)", "ሳይን ቦርድ", "100 ፎቶ Soft Copy"] },
            { title: "Silver Package", price: 40000, features: ["መስክ (Pre-wedding) + መርዓ መዓልቲ", "2 ካሜራማን", "1 ዓቢ ኣልቡም (30x60)", "2 ፍሬም", "ሳይን ቦርድ", "50 ቴንኪው ካርድ", "Save the Date ቪድዮ", "50 ፎቶ Print + 100 Soft Copy"] },
            { title: "Platinum Package", price: 60000, features: ["መስክ + ቀለቤት + መርዓ + መልሲ", "3 ካሜራማን + ድሮን (Drone)", "1 ዓቢ ኣልቡም (30x90) + 1 ዋሌት ኣልቡም", "3 ፍሬም + ሳይን ቦርድ", "100 ቴንኪው ካርድ", "1 ሲኒማቲክ ትሬይለር", "100 ፎቶ ፕሪንት + 100 Soft Copy", "1 ፍለሽ 64 GB"] },
            { title: "VIP / Royal Package", price: 90000, vip: true, features: ["ብራይዳል ሻወር + መስክ (2 ቦታ) + ቀለበት + መርዓ + ሙሉእ መልሲ", "4 ካሜራማን + ድሮን + ጊምባል", "2 ዓበይቲ VIP ኣልቡም + 2 ዋሌት ኣልቡም", "4 ዓበይቲ ፍሬም + ሳይን ቦርድ", "100 ቴንኪው ካርድ", "Love Story ቪድዮ + Reels", "100 ፎቶ ፕሪንት + 100 Soft Copy", "1 ፍለሽ 128 GB"] }
        ]
    },
    {
        id: "prewedding",
        name: "2. ናይ መስክ ፓኬጅ",
        isRental: false,
        packages: [
            { title: "Standard Package", price: 6000, features: ["ናይ ደገ ስእሊ", "1 ካሜራማን", "50 ዝተስተኻኸሉ ፎቶታት (Soft Copy)", "1 ፍሬም (30x45)"] },
            { title: "Silver Package", price: 12000, features: ["2 ዝተፈላለየ ክዳን", "2 ናይ ደገ ቦታታት", "2 ካሜራማን + ጊምባል", "50 ዝተስተኻኸሉ ፎቶታት", "1 ደቒቕ Save the Date ቪድዮ", "1 ዓቢ ፍሬም (40x60)"] },
            { title: "Platinum Package", price: 20000, features: ["ስቱድዮ + 2 ናይ ደገ ቦታታት (3 ዓይነት ክዳን)", "2 ካሜራማን + ድሮን", "1 ንእሽቶ ኣልቡም (20x60)", "2 ፍሬማት", "2–3 ደቒቕ ሲኒማቲክ Love Story ቪድዮ", "50 Soft Copy + 50 ዝተስተኻኸሉ ፎቶታት"] },
            { title: "VIP Package", price: 30000, vip: true, features: ["ሙሉእ መዓልቲ ሽፋን (ስቱድዮ + 3 ቦታታት)", "3 ካሜራማን + ድሮን + ጊምባል", "1 ዓቢ ኣልቡም (30x60)", "2 ዓበይቲ ፍሬማት + ሳይን ቦርድ", "ሙሉእ Love Story Interview ቪድዮ + Reels", "100 ፎቶ Print + 100 Soft Copy"] }
        ]
    },
    {
        id: "engagement",
        name: "3. ናይ ቀለበት ፓኬጅ",
        isRental: false,
        packages: [
            { title: "Standard Package", price: 8000, features: ["ቀለበት ስነ-ስርዓት (1 ሰዓት ቪድዮ)", "1 ፎቶ + 1 ቪድዮ ካሜራ", "1 ንእሽቶ ኣልቡም (20x60)", "1 ፍሬም + 100 Soft Copy"] },
            { title: "Silver Package", price: 15000, features: ["ቀለበት ሙሉእ መዓልቲ + ሓጺር Outdoor ቀረፃ", "2 ካሜራማን", "1 ዓቢ ኣልቡም (30x60)", "2 ፍሬም + 1 ደቒቕ Reels", "50 ፎቶ Print + 100 Soft Copy"] },
            { title: "Platinum Package", price: 25000, features: ["ስቱድዮ/ደገ ስእሊ + ቀለበት ሙሉእ መዓልቲ", "2 ካሜራማን + ድሮን", "1 ዓቢ ኣልቡም (30x90) + ዋሌት ኣልቡም", "2 ፍሬም + ሳይን ቦርድ", "ሲኒማቲክ ትሬይለር", "100 ፎቶ Print + 100 Soft Copy"] },
            { title: "VIP Package", price: 35000, vip: true, features: ["Pre-engagement (2 ቦታ) + ቀለበት ሙሉእ መዓልቲ", "3 ካሜራማን + ድሮን + ጊምባል", "1 VIP ኣልቡም + 1 ንእሽቶ + ዋሌት", "3 ፍሬም + ሳይን ቦርድ + 50 ቴንኪው ካርድ", "Love Story ቪድዮ", "100 ፎቶ Print + 100 Soft Copy"] }
        ]
    },
    {
        id: "christening",
        name: "4. ናይ ክርስትና ፓኬጅ",
        isRental: false,
        packages: [
            { title: "Standard Package", price: 12000, features: ["ቤተክርስትያንን ድግስን (1 ሰዓት ቪድዮ)", "1 ፎቶ + 1 ቪድዮ ካሜራ", "1 ንእሽቶ ኣልቡም (20x60)", "1 ፍሬም + 50 ፎቶ Soft Copy"] },
            { title: "Silver Package", price: 20000, features: ["ስቱድዮ ስእሊ ህጻን + ሙሉእ መዓልቲ ክርስትና", "2 ካሜራማን", "1 ዓቢ ኣልቡም (30x60)", "2 ፍሬም + 1 ደቒቕ Reels", "50 ፎቶ Prints + 50 Soft Copy"] },
            { title: "Platinum Package", price: 30000, features: ["ስቱድዮ/ናይ ደገ ስእሊ ህጻን + ሙሉእ ክርስትና", "2 ካሜራማን + ድሮን", "1 ዓቢ ኣልቡም (30x90) + ዋሌት", "2 ፍሬም + ሳይን ቦርድ + ሲኒማቲክ ትሬይለር", "100 ፎቶ Prints + 100 Soft Copy"] },
            { title: "VIP Package", price: 40000, vip: true, features: ["ፍሉይ Theme Shoot + ሙሉእ ክርስትና", "3 ካሜራማን + ድሮን + ጊምባል", "1 VIP ኣልቡም + 1 ንእሽቶ + ዋሌት", "3 ፍሬም + ሳይን ቦርድ + 50 ቴንኪው ካርድ", "Family Wishes ቪድዮ", "100 ፎቶ Prints + 100 Soft Copy"] }
        ]
    },
    {
        id: "maternity",
        name: "5. ሓማውትን ቤቢ ሻወርን",
        isRental: false,
        packages: [
            { title: "Standard Package", price: 10000, features: ["1 ሰዓት ቪድዮ ቀረፃ", "1 ፎቶ + 1 ቪድዮ ካሜራ", "1 ንእሽቶ ኣልቡም (20x45)", "1 ፍሬም + 50 ፎቶ Soft Copy"] },
            { title: "Silver Package", price: 18000, features: ["2 ሰዓት ቪድዮ ቀረፃ", "2 ካሜራማን", "1 መደበኛ ኣልቡም (20x60)", "2 ፍሬም + 1 ደቒቕ Reels", "50 ፎቶ Prints + 50 Soft Copy"] },
            { title: "Platinum Package", price: 25000, features: ["ስቱድዮ + ገዛ ሙሉእ ቀረፃ", "2 ካሜራማን + ጊምባል", "1 ዓቢ ኣልቡም (30x60) + ዋሌት", "2 ፍሬም + ሳይን ቦርድ + 2 ደቒቕ ትሬይለር", "100 ፎቶ Prints + 50 Soft Copy"] },
            { title: "VIP Package", price: 38000, vip: true, features: ["ስቱድዮ + 2 ናይ ደገ ቦታ + ሙሉእ ቀረፃ", "3 ካሜራማን + ድሮን + ጊምባል", "1 VIP ኣልቡም + ዋሌት", "3 ፍሬም + ሳይን ቦርድ + 15 ቴንኪው ካርድ", "Parents’ Message ቪድዮ", "100 ፎቶ Prints + 100 Soft Copy"] }
        ]
    },
    {
        id: "birthday",
        name: "6. ናይ ልደት ፓኬጅ",
        isRental: false,
        packages: [
            { title: "Standard Package", price: 10000, features: ["ድግስ (3 ሰዓት)", "1 ካሜራማን", "1 ንእሽቶ ኣልቡም (20x45)", "1 ፍሬም + 60 ፎቶ Soft Copy"] },
            { title: "Silver Package", price: 15000, features: ["ስቱድዮ Cake Smash + ድግስ (4 ሰዓት)", "2 ካሜራማን", "1 መደበኛ ኣልቡም (20x60)", "2 ፍሬም + 1 ደቒቕ Reels", "50 ፎቶ Prints + 50 Soft Copy"] },
            { title: "Platinum Package", price: 20000, features: ["ስቱድዮ/ደገ ስእሊ + ሙሉእ ድግስ", "2 ካሜራማን + ጊምባል", "1 ዓቢ ኣልቡም (30x60)", "2 ፍሬም + ሳይን ቦርድ + 2 ደቒቕ ትሬይለር", "100 ፎቶ Prints + 50 Soft Copy"] },
            { title: "VIP Package", price: 30000, vip: true, features: ["Theme Shoot + ሙሉእ ድግስ", "3 ካሜራማን + ድሮን", "1 VIP ኣልቡም + ዋሌት", "3 ፍሬም + ሳይን ቦርድ + ሲኒማቲክ ትሬይለር", "100 ፎቶ Prints + 100 Soft Copy"] }
        ]
    },
    {
        id: "graduation",
        name: "7. ናይ ምረቓ ፓኬጅ",
        isRental: false,
        packages: [
            { title: "Standard Package", price: 2500, features: ["1 ሰዓት ስቱድዮ", "15 ዝተስተኻኸሉ ፎቶታት", "1 ፍሬም (30x45)"] },
            { title: "Silver Package", price: 8000, features: ["ስቱድዮ + 1 Outdoor", "30 ፎቶታት Soft Copy", "1 ደቒቕ Reels", "2 ፍሬም"] },
            { title: "Platinum Package", price: 15000, features: ["Outdoor + ዩኒቨርሲቲ + ድግስ (4 ሰዓት)", "1 መደበኛ ኣልቡም (20x60)", "2 ፍሬም + ሙሉእ ቪድዮ", "50 ፎቶ Prints"] },
            { title: "VIP Package", price: 25000, vip: true, features: ["Outdoor (2 ቦታ) + ሙሉእ መዓልቲ ድግስ", "2 ካሜራማን + ድሮን", "1 ዓቢ ኣልቡም + ዋሌት", "3 ፍሬም + ሳይን ቦርድ + ሲኒማቲክ ትሬይለር", "50 ፎቶ Prints + 50 Soft Copy"] }
        ]
    },
    {
        id: "corporate",
        name: "8. ትካላትን ማሕበራትን",
        isRental: false,
        packages: [
            { title: "ፍርቂ መዓልቲ / Half-Day", price: 15000, features: ["ክሳብ 4 ሰዓት", "2 ካሜራማን", "ሙሉእ ፎቶን ቪድዮን"] },
            { title: "ሙሉእ መዓልቲ / Full-Day", price: 25000, features: ["ክሳብ 8 ሰዓት", "2 ካሜራማን + ጊምባል", "ሃይላይት + ሙሉእ ሽፋን", "ሙሉእ ፎቶን ቪድዮን"] },
            { title: "መፋለጢ ቪድዮ / Commercial Ad", price: 25000, features: ["4K ፕሮፌሽናል መፋለጢ", "Voice-over + Light + ድሮን", "ሙሉእ ቪድዮ ኢዲቲንግ", "VFX / Motion Design & Graphics"] },
            { title: "VIP Event", price: 30000, vip: true, features: ["3 ካሜራማን + ድሮን", "ሙሉእ ፕሮግራም ቀረፃ", "ሙሉእ ስራሕቲ ኢዲቲንግ"] }
        ]
    },
    {
        id: "banner",
        name: "9. ባነር ዲዛይንን ህትመትን",
        isRental: false,
        packages: [
            { title: "ባነር ዲዛይን ጥራይ (Design Only)", price: 1000, features: ["ፕሮፌሽናል ግራፊክ ዲዛይን", "ንህትመት ድሉው ፋይል (Print Ready)"] },
            { title: "መደበኛ ባነር ምስ ህትመቱ (Vinyl Banner)", price: 1200, features: ["1,200 ETB ንሓደ ትርብዒት ሜትሮ (per sq. meter)", "ጥራት ዘለዎ ህትመት ምስ ዲዛይኑ"] }
        ]
    },
    {
        id: "rental",
        name: "10. ኣገልግሎት ኪራይ (Rental)",
        isRental: true,
        packages: [
            { title: "ድሮን (Drone) ጥራይ", price: 5000, features: ["4K ሲኒማቲክ ድሮን ኪራይ"] },
            { title: "ካሜራ ኪራይ (Camera)", price: 3000, features: ["ፕሮፌሽናል ፎቶን ቪድዮን ካሜራ"] },
            { title: "ጊምባል ኪራይ (Gimbal)", price: 2000, features: ["ንጽፉፍ ምንቅስቓስ ቪድዮ ዝኸውን ስታቢላይዘር"] },
            { title: "ስቱድዮ ኪራይ (Studio)", price: 1000, features: ["ንሓደ ሰዓት (Per One Hour) ምስ ሙሉእ መብራህቲ"] }
        ]
    }
];
let selectedCategory = catalog[0];
let selectedPackage = null;
let blockedDates = [];

async function loadAvailability() {
    try {
        const res = await fetch(`${BACKEND_URL}/api/availability`);
        const data = await res.json();
        blockedDates = data.unavailable_dates || [];
    } catch (e) {
        console.log("Availability check skipped.");
    }
}

function renderTabs() {
    const tabsEl = document.getElementById("categoryTabs");
    tabsEl.innerHTML = catalog.map(cat => `
        <button class="tab-pill ${cat.id === selectedCategory.id ? 'active' : ''}" 
                onclick="selectCategory('${cat.id}')">
            ${cat.name}
        </button>
    `).join('');
}

function selectCategory(catId) {
    selectedCategory = catalog.find(c => c.id === catId);
    renderTabs();
    renderPackages();
}

function renderPackages() {
    const listEl = document.getElementById("packagesList");
    listEl.innerHTML = selectedCategory.packages.map((pkg, idx) => `
        <div class="package-card ${pkg.vip ? 'vip' : ''}">
            <div class="pkg-header">
                <span class="pkg-title">${pkg.title}</span>
                <span class="pkg-price">${pkg.price.toLocaleString()} ETB</span>
            </div>
            <ul class="pkg-features">
                ${pkg.features.map(f => `<li>${f}</li>`).join('')}
            </ul>
            <button class="btn-book" onclick="openBookingModal(${idx})">BOOK NOW</button>
        </div>
    `).join('');
}

function openBookingModal(pkgIndex) {
    selectedPackage = selectedCategory.packages[pkgIndex];
    document.getElementById("modalPkgTitle").innerText = `${selectedCategory.name} - ${selectedPackage.title}`;
    document.getElementById("spiritualBox").style.display = selectedCategory.isRental ? "none" : "flex";
    document.getElementById("isSpiritual").checked = false;
    updatePriceCalculations();
    document.getElementById("bookingModal").style.display = "block";
}

function closeModal() {
    document.getElementById("bookingModal").style.display = "none";
}

function updatePriceCalculations() {
    if (!selectedPackage) return;
    const isSpiritual = document.getElementById("isSpiritual").checked;
    let total = selectedPackage.price;

    if (isSpiritual && !selectedCategory.isRental) {
        total = total * 0.75;
    }

    const depositRate = selectedCategory.isRental ? 1.0 : 0.5;
    const depositAmount = total * depositRate;
    const percentText = selectedCategory.isRental ? "100% ሙሉእ ክፍሊት" : "50% ፍርቂ ሕሳብ";

    document.getElementById("depositWarning").innerHTML = 
        "⚠️ ዕለት ንምሓዝ <strong>" + percentText + " (" + depositAmount.toLocaleString() + " ETB)</strong> " +
        "ናብ <strong>ቅዱስ ሰለሞን ግርማይ</strong> ብምስዳድ ናይቲ ክፍሊት ስክሪንሾት ኣብ ታሕቲ ስቐሉ።" +
        "<br><small>(ጠቕላላ ዋጋ: " + total.toLocaleString() + " ETB)</small>";
}

document.getElementById("eventDate").addEventListener("change", function() {
    const val = this.value;
    const statusEl = document.getElementById("dateStatus");
    const submitBtn = document.getElementById("submitBtn");

    if (blockedDates.includes(val)) {
        statusEl.style.color = "var(--danger)";
        statusEl.innerText = "❌ ይቕሬታ! እዛ ዕለት እዚኣ ሙሉእ ብሙሉእ ተታሒዛ እያ (Fully Booked)። ካልእ ዕለት ምረጹ።";
        submitBtn.disabled = true;
    } else {
        statusEl.style.color = "var(--success)";
        statusEl.innerText = "✅ እዛ ዕለት ክፍቲ እያ (Available)";
        submitBtn.disabled = false;
    }
});

document.getElementById("bookingForm").addEventListener("submit", async function(e) {
    e.preventDefault();
    const submitBtn = document.getElementById("submitBtn");
    submitBtn.disabled = true;
    submitBtn.innerText = "ይለኣኽ ኣሎ... (Sending...)";

    const isSpiritual = document.getElementById("isSpiritual").checked;
    let total = selectedPackage.price;
    if (isSpiritual && !selectedCategory.isRental) total *= 0.75;
    const deposit = selectedCategory.isRental ? total : total * 0.5;

    const user = tg.initDataUnsafe?.user || {};
    const formData = new FormData();
    formData.append("user_id", user.id || "Unknown");
    formData.append("username", user.username ? `@${user.username}` : "No Username");
    formData.append("full_name", document.getElementById("fullName").value);
    formData.append("phone", document.getElementById("phone").value);
    formData.append("category", selectedCategory.name);
    formData.append("package_title", selectedPackage.title);
    formData.append("is_spiritual", isSpiritual ? "እወ (25% OFF)" : "ኣይኮነን");
    formData.append("total_price", total);
    formData.append("deposit_amount", deposit);
    formData.append("event_date", document.getElementById("eventDate").value);
    formData.append("time_slot", document.getElementById("timeSlot").value);
    formData.append("location", document.getElementById("location").value);
    formData.append("tx_id", document.getElementById("txId").value);
    formData.append("notes", document.getElementById("notes").value);
    formData.append("receipt", document.getElementById("receiptFile").files[0]);

    try {
        const response = await fetch(`${BACKEND_URL}/api/submit_order`, {
            method: "POST",
            body: formData
        });
        const result = await response.json();

                if (result.status === "ok") {
            closeModal();
            document.getElementById("successModal").style.display = "block";
        } else {
            alert("ጌጋ ተፈጢሩ: " + result.message);
        }

    } catch (err) {
        alert("ምስ ሰርቨር ምርኻብ ኣይተኻእለን። በጃኹም ደጊምኩም ፈትኑ።");
    } finally {
        submitBtn.disabled = false;
        submitBtn.innerText = "ትእዛዝ ለኣኽ (Submit Order)";
    }
});

function finishOrder() {
    document.getElementById("successModal").style.display = "none";
    tg.close();
}

renderTabs();
renderPackages();
loadAvailability();
