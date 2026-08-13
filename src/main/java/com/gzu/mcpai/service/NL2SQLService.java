package com.gzu.mcpai.service;

import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.gzu.mcpai.model.*;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.stereotype.Service;
import org.springframework.web.reactive.function.client.WebClient;

import java.util.List;
import java.util.Map;
import java.util.concurrent.Executor;

@Service
public class NL2SQLService {

    private static final Logger log = LoggerFactory.getLogger(NL2SQLService.class);
    private final WebClient pythonAiClient;
    private final ObjectMapper objectMapper;
    private final Executor sseExecutor;

    public NL2SQLService(WebClient pythonAiClient,
                         ObjectMapper objectMapper,
                         @Qualifier("sseExecutor") Executor sseExecutor) {
        this.pythonAiClient = pythonAiClient;
        this.objectMapper = objectMapper;
        this.sseExecutor = sseExecutor;
    }

    public SqlResult executeNL2SQL(String query, List<TableInfo> tables, List<FieldInfo> fields) {
        try {
            Map<String, Object> requestBody = Map.of(
                    "query", query,
                    "tables", tables,
                    "fields", fields
            );

            String response = pythonAiClient.post()
                    .uri("/api/nl2sql/generate")
                    .bodyValue(requestBody)
                    .retrieve()
                    .bodyToMono(String.class)
                    .block();

            return objectMapper.readValue(response, SqlResult.class);
        } catch (Exception e) {
            log.error("NL2SQL execution failed", e);
            return SqlResult.builder()
                    .success(false)
                    .error("NL2SQL execution failed: " + e.getMessage())
                    .build();
        }
    }

    public Map<String, Object> rewriteQuery(String query) {
        try {
            Map<String, Object> requestBody = Map.of("query", query);

            String response = pythonAiClient.post()
                    .uri("/api/nl2sql/rewrite")
                    .bodyValue(requestBody)
                    .retrieve()
                    .bodyToMono(String.class)
                    .block();

            return objectMapper.readValue(response, new TypeReference<Map<String, Object>>() {});
        } catch (Exception e) {
            log.error("Query rewrite failed", e);
            return Map.of("rewritten_query", query, "error", e.getMessage());
        }
    }

    public List<Map<String, Object>> rankFields(String query, List<FieldInfo> fields) {
        try {
            Map<String, Object> requestBody = Map.of(
                    "query", query,
                    "fields", fields
            );

            String response = pythonAiClient.post()
                    .uri("/api/nl2sql/rank-fields")
                    .bodyValue(requestBody)
                    .retrieve()
                    .bodyToMono(String.class)
                    .block();

            return objectMapper.readValue(response, new TypeReference<List<Map<String, Object>>>() {});
        } catch (Exception e) {
            log.error("Field ranking failed", e);
            return List.of();
        }
    }
}