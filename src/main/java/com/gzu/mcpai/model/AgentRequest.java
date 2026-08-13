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
public class AgentRequest {
    private String query;
    private String mode;
    private String sessionId;
    private Map<String, Object> context;

    public enum AgentMode {
        REACT, PLAN_EXECUTOR
    }
}