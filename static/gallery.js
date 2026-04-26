const PREVIEW_GRID_SIZE = 32;

document.querySelectorAll(".gallery-preview").forEach((previewCanvas) => {
    const previewContext = previewCanvas.getContext("2d");
    const pixelGrid = JSON.parse(previewCanvas.dataset.pixelGrid);
    const cellSize = previewCanvas.width / PREVIEW_GRID_SIZE;

    for (let rowIndex = 0; rowIndex < PREVIEW_GRID_SIZE; rowIndex += 1) {
        for (let columnIndex = 0; columnIndex < PREVIEW_GRID_SIZE; columnIndex += 1) {
            previewContext.fillStyle = pixelGrid[rowIndex][columnIndex];
            previewContext.fillRect(
                columnIndex * cellSize,
                rowIndex * cellSize,
                cellSize,
                cellSize
            );
        }
    }
});
