document.addEventListener('DOMContentLoaded', function() {
    const parseForm = document.getElementById('parseForm');
    if (!parseForm) return;

    parseForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const url = document.getElementById('urlInput').value;
        const formData = new FormData();
        formData.append('url', url);

        const resultDiv = document.getElementById('result');
        const resultContent = document.getElementById('resultContent');
        const downloadSection = document.getElementById('downloadSection');
        const downloadBtn = document.getElementById('downloadBtn');

        // Скрываем кнопку скачивания перед новым запросом
        downloadSection.style.display = 'none';

        // Показываем загрузку
        resultDiv.style.display = 'block';
        resultDiv.className = 'result';
        resultContent.textContent = 'Загрузка содержимого...';

        try {
            const response = await fetch('/parse/', {
                method: 'POST',
                body: formData
            });
            const data = await response.json();

            // Форматируем JSON красиво
            resultContent.textContent = JSON.stringify(data, null, 2);

            // Если успех — показываем кнопку скачивания
            if (data.saved_to) {
                downloadBtn.href = `/download/?path=${encodeURIComponent(data.saved_to)}`;
                downloadSection.style.display = 'block';
                resultDiv.className = 'result';
            } else if (data.error) {
                resultDiv.className = 'result error';
            }
        } catch (error) {
            resultDiv.className = 'result error';
            resultContent.textContent = `Ошибка сети: ${error.message}`;
        }
    });
});