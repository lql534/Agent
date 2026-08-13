package com.gzu.mcpai.service;

import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.gzu.mcpai.model.AnalysisRequest;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;
import org.springframework.web.reactive.function.client.WebClient;

import java.util.List;
import java.util.Map;

@Service
public class AnalysisService {

    private static final Logger log = LoggerFactory.getLogger(AnalysisService.class);
    private final WebClient pythonAiClient;
    private final ObjectMapper objectMapper;

    public AnalysisService(WebClient pythonAiClient, ObjectMapper objectMapper) {
        this.pythonAiClient = pythonAiClient;
        this.objectMapper = objectMapper;
    }

    public Map<String, Object> analyze(AnalysisRequest request) {
        try {
            String response = pythonAiClient.post()
                    .uri("/api/analysis/" + request.getAnalysisType().toLowerCase())
                    .bodyValue(request)
                    .retrieve()
                    .bodyToMono(String.class)
                    .block();

            return objectMapper.readValue(response, new TypeReference<Map<String, Object>>() {});
        } catch (Exception e) {
            log.error("Analysis failed for type: {}", request.getAnalysisType(), e);
            return Map.of("success", false, "error", e.getMessage());
        }
    }

    public Map<String, Object> trendAnalysis(String query, String tableName, String targetField) {
        return callAnalysis("trend", query, tableName, targetField);
    }

    public Map<String, Object> cycleAnalysis(String query, String tableName, String targetField) {
        return callAnalysis("cycle", query, tableName, targetField);
    }

    public Map<String, Object> anomalyAnalysis(String query, String tableName, String targetField) {
        return callAnalysis("anomaly", query, tableName, targetField);
    }

    public Map<String, Object> correlationAnalysis(String query, String tableName, String targetField) {
        return callAnalysis("correlation", query, tableName, targetField);
    }

    public Map<String, Object> causalAnalysis(String query, String tableName, String targetField) {
        return callAnalysis("causal", query, tableName, targetField);
    }

    private Map<String, Object> callAnalysis(String type, String query, String tableName, String targetField) {
        try {
            Map<String, Object> requestBody = Map.of(
                    "query", query,
                    "table_name", tableName,
                    "target_field", targetField
            );

            String response = pythonAiClient.post()
                    .uri("/api/analysis/" + type)
                    .bodyValue(requestBody)
                    .retrieve()
                    .bodyToMono(String.class)
                    .block();

            return objectMapper.readValue(response, new TypeReference<Map<String, Object>>() {});
        } catch (Exception e) {
            log.error("{} analysis failed", type, e);
            return Map.of("success", false, "error", e.getMessage());
        }
    }
}