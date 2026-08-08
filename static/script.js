function copyText(text){

    navigator.clipboard.writeText(text);

    alert("Copied!");

}

function showLoading(message="Generating AI content..."){
    document.getElementById("loading-text").innerText = message;
    document.getElementById("loading-overlay").style.display = "flex";
}