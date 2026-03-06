package com.krishi.app.repository;

import java.util.List;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import com.krishi.app.model.DiseasePrediction;

@Repository
public interface DiseasePredictionRepository extends JpaRepository<DiseasePrediction, Long> {

    List<DiseasePrediction> findTop10ByOrderByPredictedAtDesc();

    List<DiseasePrediction> findByCropIdOrderByPredictedAtDesc(Long cropId);

    List<DiseasePrediction> findByDiseaseNameOrderByPredictedAtDesc(String diseaseName);
}
