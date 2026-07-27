import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize

# 1) Put your evaluation results into lists (replace these with your real variables):
models     = ["k‑NN", "Random Forest", "SGD Classifier", "MLP",
              "Custom Deep Network", "Pre‑trained Model"]
accuracy   = [knn_accuracy, rf_accuracy, sgd_accuracy, mlp_accuracy, cnn_accuracy, vgg_accuracy]
precision  = [knn_precision, rf_precision, sgd_precision, mlp_precision, cnn_precision, vgg_precision]
recall     = [knn_recall, rf_recall, sgd_recall, mlp_recall, cnn_recall, vgg_recall]
f1_score   = [knn_f1, rf_f1, sgd_f1, mlp_f1, cnn_f1, vgg_f1]

# 2) Build a DataFrame
df = pd.DataFrame({
    "Model":      models,
    "Accuracy":   accuracy,
    "Precision":  precision,
    "Recall":     recall,
    "F1‑Score":   f1_score
})

# 3) Prepare the numeric array and normalize
values = df[["Accuracy","Precision","Recall","F1‑Score"]].values
norm   = Normalize(vmin=values.min(), vmax=values.max())

# 4) Create a navy‑green → navy‑blue colormap
cmap = LinearSegmentedColormap.from_list("navy_green_blue", ["#006400", "#000080"])

# 5) Map each cell value to a color
cell_colors = cmap(norm(values))

# 6) Plot the table
fig, ax = plt.subplots(figsize=(8, 3))
ax.axis("off")

tbl = ax.table(
    cellText=np.round(values, 2),
    cellColours=cell_colors,
    rowLabels=df["Model"],
    colLabels=df.columns[1:],
    cellLoc="center",
    loc="center"
)

# 7) Style the header row
for col_idx in range(1, len(df.columns)):
    tbl[(0, col_idx)].set_facecolor("#003f5c")      # navy‑blue header
    tbl[(0, col_idx)].set_text_props(color="white")

# 8) Tweak font sizes & scaling
tbl.auto_set_font_size(False)
tbl.set_fontsize(12)
tbl.scale(1, 1.5)

# 9) Save to file
plt.savefig("evaluation_metrics_table.png", bbox_inches="tight")
plt.show()
