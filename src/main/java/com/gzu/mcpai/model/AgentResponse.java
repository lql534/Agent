package com.gzu.mcpai.model;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.util.List;
import java.util.Map;

@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class AgentResponse {
    private String sessionId;
    private String status;
    private String think;
    private String act;
    private String result;
    private List<Map<String, Object>> steps;
    private String sql;
    private List<Map<String, Object>> data;
    private String plan;
    private List<String> planSteps;
    private int currentStep;
}