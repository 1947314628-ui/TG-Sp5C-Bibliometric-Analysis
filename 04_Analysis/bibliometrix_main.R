# Tier A: bibliometrix full analysis pipeline
# Input: savedrecs_229.txt (WoS Full Record export)
# Output: trends, networks, keywords, thematic evolution

library(bibliometrix)
library(openxlsx)

# ---- 0. Load data ----
raw_path <- "../02_RawData/savedrecs_229.txt"
M <- convert2df(raw_path, dbsource = "wos", format = "plaintext")
cat(sprintf("Loaded %d documents\n", nrow(M)))

# ---- 1. Summary statistics ----
results <- biblioAnalysis(M)
sink("../08_Tables/00_Bibliometrix_Summary.txt")
summary(results, k=20)
sink()

# ---- 2. Annual production trend ----
annual <- results$Years
write.csv(data.frame(Year=names(annual), Articles=as.numeric(annual)),
          "../08_Tables/01_Annual_Production.csv", row.names=FALSE)

# Plot
png("../07_Figures/A1_Annual_Trend.png", width=3000, height=1800, res=300)
barplot(annual, col="#2C3E50", border=NA, las=2,
        main="Annual Scientific Production", ylab="Articles", xlab="Year")
dev.off()

# ---- 3. Country collaboration ----
# Top countries
country_prod <- results$CountryCollaboration
write.csv(data.frame(Country=names(country_prod), Articles=as.numeric(country_prod)),
          "../08_Tables/02_Country_Production.csv", row.names=FALSE)

# Country collaboration network (MCP = Multiple Country Publications)
# Note: bibliometrix handles this via metaTagExtraction for corresponding author country

# ---- 4. Author & Institution analysis ----
# Top authors
top_authors <- results$Authors[1:20]
write.csv(data.frame(Author=names(top_authors), Articles=as.numeric(top_authors)),
          "../08_Tables/03_Top_Authors.csv", row.names=FALSE)

# Top affiliations
top_affil <- results$Affiliations
if(length(top_affil) > 0) {
  write.csv(data.frame(Affiliation=names(top_affil), Articles=as.numeric(top_affil)),
            "../08_Tables/04_Top_Affiliations.csv", row.names=FALSE)
}

# ---- 5. Keyword analysis ----
# Author Keywords (DE)
DE <- M$DE
kw_de <- sort(table(unlist(strsplit(DE, ";"))), decreasing=TRUE)
write.csv(data.frame(Keyword=names(kw_de), Frequency=as.numeric(kw_de)),
          "../08_Tables/05_Author_Keywords.csv", row.names=FALSE)

# Keywords Plus (ID)
ID <- M$ID
kw_id <- sort(table(unlist(strsplit(ID, ";"))), decreasing=TRUE)
write.csv(data.frame(Keyword=names(kw_id), Frequency=as.numeric(kw_id)),
          "../08_Tables/06_Keywords_Plus.csv", row.names=FALSE)

# ---- 6. Co-occurrence network (Keywords) ----
NetMatrix <- biblioNetwork(M, analysis="co-occurrences", network="keywords", sep=";")
net <- networkPlot(NetMatrix, normalize="association", n=50,
                   Title="Keyword Co-occurrence", type="auto",
                   size=TRUE, remove.multiple=TRUE, labelsize=0.5)

# ---- 7. Thematic Map ----
# Strategic diagram
Map <- thematicMap(M, field="ID", n=250, minfreq=5,
                   stemming=FALSE, size=0.5, repel=TRUE)

# ---- 8. Conceptual Structure (MCA) ----
CS <- conceptualStructure(M, field="ID", method="MCA",
                          minDegree=4, k.max=8, stemming=FALSE, labelsize=8)

# ---- 9. Source impact ----
sources <- results$Sources[1:20]
write.csv(data.frame(Source=names(sources), Articles=as.numeric(sources)),
          "../08_Tables/07_Top_Sources.csv", row.names=FALSE)

cat("\n=== Tier A complete ===\n")
cat(sprintf("Documents: %d\n", nrow(M)))
cat(sprintf("Sources (journals): %d\n", length(results$Sources)))
cat(sprintf("Keywords (DE): %d\n", length(kw_de)))
cat(sprintf("Keywords (ID): %d\n", length(kw_id)))
cat(sprintf("Authors: %d\n", length(results$Authors)))
cat(sprintf("Countries: %d\n", length(country_prod)))
cat(sprintf("Timespan: %s - %s\n", min(M$PY), max(M$PY)))
