const GRID_SIZE = 32;
const CELL_SIZE = 20;

const canvas = document.getElementById("pixel-canvas");
const context = canvas.getContext("2d");
const saveForm = document.getElementById("save-form");
const canvasNameInput = document.getElementById("canvas-name");
const saveButton = document.getElementById("save-button");
const saveMessage = document.getElementById("save-message");
const paletteContainer = document.getElementById("palette");

const initialGrid = JSON.parse(document.getElementById("initial-grid-data").textContent);
const palette = JSON.parse(document.getElementById("palette-data").textContent);

const state = {
    activeColor: palette[0],
    grid: initialGrid.map((row) => row.slice()),
    isDrawing: false,
};

function setMessage(message, type) {
    saveMessage.textContent = message;
    saveMessage.className = `message ${type}`;
}

function drawGrid() {
    context.clearRect(0, 0, canvas.width, canvas.height);

    for (let rowIndex = 0; rowIndex < GRID_SIZE; rowIndex += 1) {
        for (let columnIndex = 0; columnIndex < GRID_SIZE; columnIndex += 1) {
            context.fillStyle = state.grid[rowIndex][columnIndex];
            context.fillRect(
                columnIndex * CELL_SIZE,
                rowIndex * CELL_SIZE,
                CELL_SIZE,
                CELL_SIZE
            );

            context.strokeStyle = "#D0D7DE";
            context.strokeRect(
                columnIndex * CELL_SIZE,
                rowIndex * CELL_SIZE,
                CELL_SIZE,
                CELL_SIZE
            );
        }
    }
}

function createPaletteButtons() {
    palette.forEach((color) => {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "palette-swatch";
        button.style.backgroundColor = color;
        button.setAttribute("aria-label", `Use ${color}`);
        button.dataset.color = color;

        if (color === state.activeColor) {
            button.classList.add("active");
        }

        button.addEventListener("click", () => {
            state.activeColor = color;
            document.querySelectorAll(".palette-swatch").forEach((swatch) => {
                swatch.classList.toggle("active", swatch.dataset.color === color);
            });
        });

        paletteContainer.appendChild(button);
    });
}

function eventToCell(event) {
    const rect = canvas.getBoundingClientRect();
    const columnIndex = Math.floor(((event.clientX - rect.left) / rect.width) * GRID_SIZE);
    const rowIndex = Math.floor(((event.clientY - rect.top) / rect.height) * GRID_SIZE);

    if (
        rowIndex < 0 ||
        rowIndex >= GRID_SIZE ||
        columnIndex < 0 ||
        columnIndex >= GRID_SIZE
    ) {
        return null;
    }

    return { rowIndex, columnIndex };
}

function paintCell(event) {
    const cell = eventToCell(event);
    if (!cell) {
        return;
    }

    const { rowIndex, columnIndex } = cell;
    if (state.grid[rowIndex][columnIndex] === state.activeColor) {
        return;
    }

    state.grid[rowIndex][columnIndex] = state.activeColor;
    drawGrid();
}

canvas.addEventListener("pointerdown", (event) => {
    state.isDrawing = true;
    canvas.setPointerCapture(event.pointerId);
    paintCell(event);
});

canvas.addEventListener("pointermove", (event) => {
    if (state.isDrawing) {
        paintCell(event);
    }
});

function stopDrawing(event) {
    state.isDrawing = false;
    if (canvas.hasPointerCapture(event.pointerId)) {
        canvas.releasePointerCapture(event.pointerId);
    }
}

canvas.addEventListener("pointerup", stopDrawing);
canvas.addEventListener("pointerleave", stopDrawing);
canvas.addEventListener("pointercancel", stopDrawing);

saveForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    setMessage("", "");
    saveButton.disabled = true;

    try {
        const response = await fetch("/canvases", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({
                name: canvasNameInput.value,
                pixel_data: state.grid,
            }),
        });

        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.message || "Unable to save canvas.");
        }

        setMessage(data.message, "success");
    } catch (error) {
        setMessage(error.message, "error");
    } finally {
        saveButton.disabled = false;
    }
});

createPaletteButtons();
drawGrid();
