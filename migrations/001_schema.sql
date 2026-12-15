-- Migration 001: create all application tables in the current database.
-- No CREATE DATABASE or USE statements: EthioDeploy selects the target database.

CREATE TABLE IF NOT EXISTS `category` (
  `id_category` INT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(100) NOT NULL,
  `description` VARCHAR(255) NULL DEFAULT NULL,
  `discount_percent` DECIMAL(5,2) NOT NULL DEFAULT '0.00',
  PRIMARY KEY (`id_category`),
  UNIQUE INDEX `name` (`name` ASC) VISIBLE)
ENGINE = InnoDB
AUTO_INCREMENT = 5
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_unicode_ci;


-- -----------------------------------------------------
-- Table `beneficiary`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `beneficiary` (
  `id_beneficiary` INT NOT NULL AUTO_INCREMENT,
  `full_name` VARCHAR(100) NOT NULL,
  `birth_date` DATE NOT NULL,
  `phone` VARCHAR(20) NULL DEFAULT NULL,
  `address` VARCHAR(150) NULL DEFAULT NULL,
  `status` VARCHAR(20) NOT NULL DEFAULT 'на рассмотрении',
  `id_category` INT NOT NULL,
  PRIMARY KEY (`id_beneficiary`),
  INDEX `fk_beneficiary_category` (`id_category` ASC) VISIBLE,
  CONSTRAINT `fk_beneficiary_category`
    FOREIGN KEY (`id_category`)
    REFERENCES `category` (`id_category`))
ENGINE = InnoDB
AUTO_INCREMENT = 7
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_unicode_ci;


-- -----------------------------------------------------
-- Table `point`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `point` (
  `id_point` INT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(100) NOT NULL,
  `point_type` VARCHAR(45) NOT NULL,
  `address` VARCHAR(150) NOT NULL,
  `phone` VARCHAR(20) NULL DEFAULT NULL,
  `capacity` INT NOT NULL DEFAULT '0',
  PRIMARY KEY (`id_point`))
ENGINE = InnoDB
AUTO_INCREMENT = 4
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_unicode_ci;


-- -----------------------------------------------------
-- Table `employee`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `employee` (
  `id_employee` INT NOT NULL AUTO_INCREMENT,
  `full_name` VARCHAR(100) NOT NULL,
  `position` VARCHAR(45) NOT NULL,
  `phone` VARCHAR(20) NULL DEFAULT NULL,
  `id_point` INT NOT NULL,
  PRIMARY KEY (`id_employee`),
  INDEX `fk_employee_point` (`id_point` ASC) VISIBLE,
  CONSTRAINT `fk_employee_point`
    FOREIGN KEY (`id_point`)
    REFERENCES `point` (`id_point`))
ENGINE = InnoDB
AUTO_INCREMENT = 5
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_unicode_ci;


-- -----------------------------------------------------
-- Table `application`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `application` (
  `id_application` INT NOT NULL AUTO_INCREMENT,
  `application_date` DATE NOT NULL,
  `status` VARCHAR(20) NOT NULL DEFAULT 'на рассмотрении',
  `comment` VARCHAR(255) NULL DEFAULT NULL,
  `id_beneficiary` INT NOT NULL,
  `id_employee` INT NOT NULL,
  PRIMARY KEY (`id_application`),
  INDEX `fk_application_beneficiary` (`id_beneficiary` ASC) VISIBLE,
  INDEX `fk_application_employee` (`id_employee` ASC) VISIBLE,
  CONSTRAINT `fk_application_beneficiary`
    FOREIGN KEY (`id_beneficiary`)
    REFERENCES `beneficiary` (`id_beneficiary`),
  CONSTRAINT `fk_application_employee`
    FOREIGN KEY (`id_employee`)
    REFERENCES `employee` (`id_employee`))
ENGINE = InnoDB
AUTO_INCREMENT = 7
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_unicode_ci;


-- -----------------------------------------------------
-- Table `supplier`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `supplier` (
  `id_supplier` INT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(100) NOT NULL,
  `inn` VARCHAR(12) NOT NULL,
  `phone` VARCHAR(20) NULL DEFAULT NULL,
  `address` VARCHAR(150) NULL DEFAULT NULL,
  PRIMARY KEY (`id_supplier`),
  UNIQUE INDEX `inn` (`inn` ASC) VISIBLE)
ENGINE = InnoDB
AUTO_INCREMENT = 3
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_unicode_ci;


-- -----------------------------------------------------
-- Table `delivery`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `delivery` (
  `id_delivery` INT NOT NULL AUTO_INCREMENT,
  `delivery_date` DATE NOT NULL,
  `id_supplier` INT NOT NULL,
  `id_point` INT NOT NULL,
  PRIMARY KEY (`id_delivery`),
  INDEX `fk_delivery_supplier` (`id_supplier` ASC) VISIBLE,
  INDEX `fk_delivery_point` (`id_point` ASC) VISIBLE,
  CONSTRAINT `fk_delivery_point`
    FOREIGN KEY (`id_point`)
    REFERENCES `point` (`id_point`),
  CONSTRAINT `fk_delivery_supplier`
    FOREIGN KEY (`id_supplier`)
    REFERENCES `supplier` (`id_supplier`))
ENGINE = InnoDB
AUTO_INCREMENT = 5
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_unicode_ci;


-- -----------------------------------------------------
-- Table `product`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `product` (
  `id_product` INT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(100) NOT NULL,
  `unit` VARCHAR(10) NOT NULL,
  `calories` INT NULL DEFAULT NULL,
  PRIMARY KEY (`id_product`),
  UNIQUE INDEX `name` (`name` ASC) VISIBLE)
ENGINE = InnoDB
AUTO_INCREMENT = 7
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_unicode_ci;


-- -----------------------------------------------------
-- Table `delivery_item`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `delivery_item` (
  `id_delivery_item` INT NOT NULL AUTO_INCREMENT,
  `quantity` DECIMAL(10,2) NOT NULL,
  `price` DECIMAL(10,2) NOT NULL,
  `id_delivery` INT NOT NULL,
  `id_product` INT NOT NULL,
  PRIMARY KEY (`id_delivery_item`),
  INDEX `fk_ditem_delivery` (`id_delivery` ASC) VISIBLE,
  INDEX `fk_ditem_product` (`id_product` ASC) VISIBLE,
  CONSTRAINT `fk_ditem_delivery`
    FOREIGN KEY (`id_delivery`)
    REFERENCES `delivery` (`id_delivery`),
  CONSTRAINT `fk_ditem_product`
    FOREIGN KEY (`id_product`)
    REFERENCES `product` (`id_product`))
ENGINE = InnoDB
AUTO_INCREMENT = 8
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_unicode_ci;


-- -----------------------------------------------------
-- Table `issue`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `issue` (
  `id_issue` INT NOT NULL AUTO_INCREMENT,
  `issue_date` DATE NOT NULL,
  `issue_type` VARCHAR(45) NOT NULL,
  `id_beneficiary` INT NOT NULL,
  `id_point` INT NOT NULL,
  `id_employee` INT NOT NULL,
  PRIMARY KEY (`id_issue`),
  INDEX `fk_issue_beneficiary` (`id_beneficiary` ASC) VISIBLE,
  INDEX `fk_issue_point` (`id_point` ASC) VISIBLE,
  INDEX `fk_issue_employee` (`id_employee` ASC) VISIBLE,
  CONSTRAINT `fk_issue_beneficiary`
    FOREIGN KEY (`id_beneficiary`)
    REFERENCES `beneficiary` (`id_beneficiary`),
  CONSTRAINT `fk_issue_employee`
    FOREIGN KEY (`id_employee`)
    REFERENCES `employee` (`id_employee`),
  CONSTRAINT `fk_issue_point`
    FOREIGN KEY (`id_point`)
    REFERENCES `point` (`id_point`))
ENGINE = InnoDB
AUTO_INCREMENT = 4
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_unicode_ci;


-- -----------------------------------------------------
-- Table `issue_item`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `issue_item` (
  `id_issue_item` INT NOT NULL AUTO_INCREMENT,
  `quantity` DECIMAL(10,2) NOT NULL,
  `id_issue` INT NOT NULL,
  `id_product` INT NOT NULL,
  PRIMARY KEY (`id_issue_item`),
  INDEX `fk_iitem_issue` (`id_issue` ASC) VISIBLE,
  INDEX `fk_iitem_product` (`id_product` ASC) VISIBLE,
  CONSTRAINT `fk_iitem_issue`
    FOREIGN KEY (`id_issue`)
    REFERENCES `issue` (`id_issue`),
  CONSTRAINT `fk_iitem_product`
    FOREIGN KEY (`id_product`)
    REFERENCES `product` (`id_product`))
ENGINE = InnoDB
AUTO_INCREMENT = 4
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_unicode_ci;


-- -----------------------------------------------------
-- Table `stock`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `stock` (
  `id_stock` INT NOT NULL AUTO_INCREMENT,
  `quantity` DECIMAL(10,2) NOT NULL DEFAULT '0.00',
  `id_point` INT NOT NULL,
  `id_product` INT NOT NULL,
  PRIMARY KEY (`id_stock`),
  UNIQUE INDEX `uq_stock` (`id_point` ASC, `id_product` ASC) VISIBLE,
  INDEX `fk_stock_product` (`id_product` ASC) VISIBLE,
  CONSTRAINT `fk_stock_point`
    FOREIGN KEY (`id_point`)
    REFERENCES `point` (`id_point`),
  CONSTRAINT `fk_stock_product`
    FOREIGN KEY (`id_product`)
    REFERENCES `product` (`id_product`))
ENGINE = InnoDB
AUTO_INCREMENT = 8
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_unicode_ci;
