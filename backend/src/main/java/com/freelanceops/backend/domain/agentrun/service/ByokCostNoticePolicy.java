package com.freelanceops.backend.domain.agentrun.service;

import com.freelanceops.backend.domain.agentrun.dto.request.StartAgentRunRequest.ModelSelection;

import org.springframework.http.HttpStatus;

import java.time.Instant;

/** 개인 키로 새 실행을 시작하려면 최신 비용 안내에 동의해야 한다. 금액은 서버에서 계산한다. */
public final class ByokCostNoticePolicy {
    public static final String VERSION = "byok-standard-150k-48k-2026-10-05-v1";

    private ByokCostNoticePolicy() {}

    static Instant deadline(
            String version, ModelSelection selection, Instant now, int durationSeconds) {
        if (!VERSION.equals(version)) throw refreshRequired();
        PlatformSpendTariff.validateSelection(selection);
        return now.plusSeconds(durationSeconds);
    }

    private static ByokExecutionException refreshRequired() {
        return new ByokExecutionException(
                HttpStatus.CONFLICT,
                "BYOK_COST_NOTICE_REFRESH_REQUIRED",
                "Refresh the page and review the current personal AI cost notice before starting a new run");
    }
}
