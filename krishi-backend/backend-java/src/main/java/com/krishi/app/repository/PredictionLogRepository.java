package com.krishi.app.repository;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import com.krishi.app.model.PredictionLog;

@Repository
public interface PredictionLogRepository extends JpaRepository<PredictionLog, Long> {
}
