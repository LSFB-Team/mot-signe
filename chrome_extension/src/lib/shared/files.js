export function blob_to_data_url(blob) {
    return new Promise((resolve, reject) => {
        const reader = new FileReader()
        reader.onload = event => resolve(event.target.result) // Result is the Data URL string
        reader.onerror = error => reject(error)
        reader.readAsDataURL(blob) // Start reading
    })
}

export async function data_url_to_blob(dataUrl) {
    const response = await fetch(dataUrl)
    const blob = await response.blob()
    return blob
}