package com.gzu.mcpai.model;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.util.Map;

@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class AnalysisRequest {
    private String query;
    private String analysisType;
    private String tableName;
    private String targetField;
    private Map<String, Object> params;
    private String sessionId;

    public enum AnalysisType {
        TREND, CYCLE, ANOMALY, CORRELATION, CAUSAL
    }
}