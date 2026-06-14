# bibliometrix supplementary figures + cross-validation
# Rscript: C:\Program Files\R\R-4.6.0\bin\Rscript.exe
library(bibliometrix)

# Paths
data_path <- "../02_RawData/savedrecs_229.txt"
fig_dir <- "../07_Figures"
tbl_dir <- "../08_Tables"
dir.create(fig_dir, showWarnings=FALSE, recursive=TRUE)
dir.create(tbl_dir, showWarnings=FALSE, recursive=TRUE)

# ---- Step 1: Load ----
M <- convert2df(data_path, dbsource="wos", format="plaintext")
cat(sprintf("Loaded: %d rows\n", nrow(M)))

# Filter retracted
if("DT" %in% names(M)) {
  M <- M[!grepl("Retracted", M$DT, ignore.case=TRUE), ]
  cat(sprintf("After removing retracted: %d rows\n", nrow(M)))
}

# ---- Step 1b: Summary + Cross-validate ----
results <- biblioAnalysis(M)
sink(sprintf("%s/bibliometrix_summary.txt", tbl_dir))
S <- summary(results, k=15, pause=FALSE)
sink()
cat("Summary saved\n")

# Cross-validation metrics
cat("\n=== CROSS-VALIDATION ===\n")
cat(sprintf("Documents: %d (Python: 227)\n", nrow(M)))
cat(sprintf("Sources: %d\n", length(unique(M$SO))))
cat(sprintf("Timespan: %s - %s\n", min(M$PY), max(M$PY)))

# Top countries (corresponding author)
M <- metaTagExtraction(M, Field="AU_CO", sep=";")
country_tab <- sort(table(M$AU_CO), decreasing=TRUE)[1:10]
cat("Top countries (corresponding author):\n")
print(country_tab)

# Annual production
cat("\nAnnual production:\n")
print(results$Years)

# Top journals
cat("\nTop sources:\n")
print(head(sort(results$Sources, decreasing=TRUE), 10))

# Top authors
cat("\nTop authors:\n")
print(head(sort(results$Authors, decreasing=TRUE), 10))

# ---- Step 2a: Conceptual Structure (MCA) ----
cat("\nGenerating MCA...\n")
tryCatch({
  CS <- conceptualStructure(M, field="ID", method="MCA",
    minDegree=4, clust="auto", k.max=8,
    stemming=FALSE, labelsize=8, documents=0)

  svg(sprintf("%s/FigR_conceptual_MCA.svg", fig_dir), width=9, height=7)
  print(CS$graph_terms); dev.off()
  png(sprintf("%s/FigR_conceptual_MCA.png", fig_dir), width=2700, height=2100, res=300)
  print(CS$graph_terms); dev.off()
  cat("MCA saved\n")
}, error=function(e) cat("MCA error:", e$message, "\n"))

# ---- Step 2b: Historiograph ----
cat("Generating historiograph...\n")
tryCatch({
  histResults <- histNetwork(M, min.citations=3, sep=";")
  png(sprintf("%s/FigR_histcite.png", fig_dir), width=2700, height=2100, res=300)
  histPlot(histResults, n=20, size=5, labelsize=4)
  dev.off()
  svg(sprintf("%s/FigR_histcite.svg", fig_dir), width=9, height=7)
  histPlot(histResults, n=20, size=5, labelsize=4)
  dev.off()
  cat("HistCite saved\n")
}, error=function(e) cat("HistCite error:", e$message, "\n"))

# ---- Step 2c: Thematic Map ----
cat("Generating thematic map...\n")
tryCatch({
  Map <- thematicMap(M, field="ID", n=250, minfreq=3,
    stemming=FALSE, size=0.5, n.labels=3, repel=TRUE)
  png(sprintf("%s/FigR_thematicMap.png", fig_dir), width=2700, height=2100, res=300)
  plot(Map$map); dev.off()
  svg(sprintf("%s/FigR_thematicMap.svg", fig_dir), width=9, height=7)
  plot(Map$map); dev.off()
  cat("Thematic map saved\n")
}, error=function(e) cat("Thematic map error:", e$message, "\n"))

# ---- Step 2d: Thematic Evolution ----
cat("Generating thematic evolution...\n")
tryCatch({
  years <- c(2017)
  nexus <- thematicEvolution(M, field="ID", years=years, n=250, minFreq=2)
  png(sprintf("%s/FigR_thematicEvolution.png", fig_dir), width=2700, height=2100, res=300)
  plotThematicEvolution(nexus$Nodes, nexus$Edges); dev.off()
  svg(sprintf("%s/FigR_thematicEvolution.svg", fig_dir), width=9, height=7)
  plotThematicEvolution(nexus$Nodes, nexus$Edges); dev.off()
  cat("Thematic evolution saved\n")
}, error=function(e) cat("Thematic evolution error:", e$message, "\n"))

# ---- Step 3: Three-Field Plot ----
tryCatch({
  png(sprintf("%s/FigR_threeField.png", fig_dir), width=3600, height=2400, res=300)
  threeFieldsPlot(M, fields=c("AU","DE","SO"), n=c(15,15,15))
  dev.off()
  cat("Three-field saved\n")
}, error=function(e) cat("Three-field error:", e$message, "\n"))

cat("\n=== bibliometrix pipeline complete ===\n")
