/*
  DAFTAR APLIKASI DAN SITUS APPORA
  ---------------------------------
  Edit file ini saja untuk menambah atau mengubah aplikasi. Tidak perlu menyentuh index.html.

  Setiap aplikasi ditulis satu blok { ... } dan dipisah koma.
  Isi penting:
    slug     : nama pendek untuk alamat halaman (huruf kecil, tanpa spasi), misalnya "aod"
    name     : nama yang tampil
    kind     : "apk" untuk aplikasi Android, "situs" untuk situs web
    cat      : kategori: Personalisasi, Alat, Game, Produktivitas, Sosial, Hiburan, atau Lainnya
    short    : keterangan singkat satu baris
    desc     : deskripsi lengkap
    version  : nomor versi, misalnya "1.0". NAIKKAN setiap rilis baru: pengguna yang sudah mengunduh
               versi lama akan melihat tombol "Perbarui" dan daftar "Pembaruan tersedia" di profil.
    size     : ukuran tampil, misalnya "12 MB"
    updated  : tanggal rilis, misalnya "13 Nov 2026"
    url      : tautan unduhan APK (misalnya tautan rilis GitHub), atau alamat situs untuk kind "situs".
               Selama url masih kosong, aplikasi tampil dengan tombol "Segera".
    logo     : (boleh kosong) alamat gambar logo, misalnya "logo/aod.png" kalau kamu unggah file gambarnya
    soon     : (boleh kosong) tanggal rilis "TAHUN-BULAN-TANGGAL", misalnya "2026-11-20". Sebelum tanggal itu aplikasi
               tampil "Rilis dalam N hari" (hitung mundur hanya muncul di 5 hari terakhir, selebihnya tulisan "Segera"),
               dan tombol Unduh terbuka sendiri di hari rilis. Hapus baris ini setelah rilis kalau mau rapi.

  Aplikasi yang belum siap: isi url dengan "" dan jangan pakai soon. Tampil dengan label "Segera".
  Lebih mudah: buka Appora, menu Developer, isi formulir, lalu tempel hasilnya tepat di bawah baris window.APPORA_APPS = [
*/
window.APPORA_APPS = [
  { slug: "aod", name: "AOD", kind: "apk", cat: "Alat", short: "AOD sederhana untuk layar IPS", desc: "AOD yg support untuk di gunakan di layar IPS", version: "1.0", size: "16", updated: "13 Des 2026", url: "https://github.com/kingkaff13-boop/aod-poco/releases/tag/v1.0.6", logo: "aod.png", shots: ["aod-1.jpg", "aod-2.jpg", "aod-3.jpg", "aod-4.jpg", "aod-5.jpg", "aod-6.jpg", "aod-7.jpg", "aod-8.jpg"] },
    { slug: "robot-island", name: "robot island", kind: "apk", cat: "Alat", short: "digunakan untuk beraktivitas", desc: "Robot island yaitu robot yg diam di pil untuk menemani kita sehari hari", version: "1.190", size: "", updated: "13 Des 2026", url: "https://github.com/kingkaff13-boop/dynamic-island/releases/tag/build-18", logo: "robot-island.png", shots: ["robot-island-1.jpg", "robot-island-2.jpg", "robot-island-3.jpg", "robot-island-4.jpg", "robot-island-5.jpg", "robot-island-6.jpg", "robot-island-7.jpg", "robot-island-8.jpg"] },
];
