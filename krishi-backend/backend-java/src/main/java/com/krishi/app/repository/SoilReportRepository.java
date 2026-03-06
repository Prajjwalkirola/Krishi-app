package com.krishi.app.repository;

import java.util.List;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import com.krishi.app.model.SoilReport;

@Repository
public interface SoilReportRepository extends JpaRepository<SoilReport, Long> {

    List<SoilReport> findTop10ByOrderByTestedAtDesc();

    List<SoilReport> findByCropIdOrderByTestedAtDesc(Long cropId);

    List<SoilReport> findBySoilTypeOrderByTestedAtDesc(String soilType);
}
