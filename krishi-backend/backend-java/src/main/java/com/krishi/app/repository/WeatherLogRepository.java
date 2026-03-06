package com.krishi.app.repository;

import java.util.List;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import com.krishi.app.model.WeatherLog;

@Repository
public interface WeatherLogRepository extends JpaRepository<WeatherLog, Long> {

    List<WeatherLog> findTop10ByOrderByCreatedAtDesc();

    List<WeatherLog> findByLocationOrderByCreatedAtDesc(String location);

    List<WeatherLog> findByLatitudeBetweenAndLongitudeBetweenOrderByCreatedAtDesc(
            Double latMin, Double latMax, Double lonMin, Double lonMax);
}
