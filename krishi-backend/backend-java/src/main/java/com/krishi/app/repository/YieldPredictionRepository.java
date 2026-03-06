package com.krishi.app.repository;

import java.util.List;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import com.krishi.app.model.YieldPrediction;

@Repository
public interface YieldPredictionRepository extends JpaRepository<YieldPrediction, Long> {

    List<YieldPrediction> findTop10ByOrderByPredictedAtDesc();

    List<YieldPrediction> findByCropIdOrderByPredictedAtDesc(Long cropId);
}
