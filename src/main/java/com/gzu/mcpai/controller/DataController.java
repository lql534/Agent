package com.gzu.mcpai.controller;

import com.gzu.mcpai.model.AnalysisRequest;
import com.gzu.mcpai.model.FieldInfo;
import com.gzu.mcpai.model.SqlResult;
import com.gzu.mcpai.model.TableInfo;
import com.gzu.mcpai.service.AnalysisService;
import com.gzu.mcpai.service.NL2SQLService;
import com.gzu.mcpai.service.TableRAGService;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/data")
public class DataController {

    private final TableRAGService tableRAGService;
    private final NL2SQLService nl2SQLService;
    private final AnalysisService analysisService;

    public DataController(TableRAGService tableRAGService,
                          NL2SQLService nl2SQLService,
                          AnalysisService analysisService) {
        this.tableRAGService = tableRAGService;
        this.nl2SQLService = nl2SQLService;
        this.analysisService = analysisService;
    }

    @PostMapping("/table-rag/tables")
    public ResponseEntity<List<TableInfo>> retrieveTables(@RequestBody Map<String, String> request) {
        String query = request.get("query");
        List<TableInfo> tables = tableRAGService.retrieveTables(query);
        return ResponseEntity.ok(tables);
    }

    @PostMapping("/table-rag/fields")
    public ResponseEntity<List<FieldInfo>> retrieveFields(@RequestBody Map<String, Object> request) {
        String query = (String) request.get("query");
        List<TableInfo> tables = (List<TableInfo>) request.get("tables");
        List<FieldInfo> fields = tableRAGService.retrieveFields(query, tables);
        return ResponseEntity.ok(fields);
    }

    @PostMapping("/table-rag/all")
    public ResponseEntity<Map<String, Object>> retrieveAll(@RequestBody Map<String, String> request) {
        String query = request.get("query");
        Map<String, Object> result = tableRAGService.retrieveAll(query);
        return ResponseEntity.ok(result);
    }

    @PostMapping("/nl2sql")
    public ResponseEntity<SqlResult> generateSql(@RequestBody Map<String, Object> request) {
        String query = (String) request.get("query");
        List<TableInfo> tables = (List<TableInfo>) request.getOrDefault("tables", List.of());
        List<FieldInfo> fields = (List<FieldInfo>) request.getOrDefault("fields", List.of());
        SqlResult result = nl2SQLService.executeNL2SQL(query, tables, fields);
        return ResponseEntity.ok(result);
    }

    @PostMapping("/nl2sql/rewrite")
    public ResponseEntity<Map<String, Object>> rewriteQuery(@RequestBody Map<String, String> request) {
        String query = request.get("query");
        Map<String, Object> result = nl2SQLService.rewriteQuery(query);
        return ResponseEntity.ok(result);
    }

    @PostMapping("/analysis")
    public ResponseEntity<Map<String, Object>> analyze(@RequestBody AnalysisRequest request) {
        Map<String, Object> result = analysisService.analyze(request);
        return ResponseEntity.ok(result);
    }

    @PostMapping("/analysis/{type}")
    public ResponseEntity<Map<String, Object>> analyzeByType(@PathVariable String type,
                                                              @RequestBody Map<String, Object> request) {
        String query = (String) request.get("query");
        String tableName = (String) request.getOrDefault("table_name", "");
        String targetField = (String) request.getOrDefault("target_field", "");

        Map<String, Object> result = switch (type.toLowerCase()) {
            case "trend" -> analysisService.trendAnalysis(query, tableName, targetField);
            case "cycle" -> analysisService.cycleAnalysis(query, tableName, targetField);
            case "anomaly" -> analysisService.anomalyAnalysis(query, tableName, targetField);
            case "correlation" -> analysisService.correlationAnalysis(query, tableName, targetField);
            case "causal" -> analysisService.causalAnalysis(query, tableName, targetField);
            default -> Map.of("error", "不支持的分析类型: " + type);
        };
        return ResponseEntity.ok(result);
    }
}