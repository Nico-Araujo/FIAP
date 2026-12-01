# Instale os pacotes se não tiver: 
# install.packages(c("shiny", "shinydashboard", "RSQLite", "DBI", "ggplot2", "dplyr"))

library(shiny)
library(shinydashboard)
library(RSQLite)
library(DBI)
library(ggplot2)
library(dplyr)

# --- CONFIGURAÇÃO ---
# O R vai procurar o banco na mesma pasta do script
db_path <- "safety_industry.db"

# --- UI (INTERFACE) ---
ui <- dashboardPage(
  skin = "red",
  dashboardHeader(title = "🛡️ Fiscal Indústria 4.0"),
  
  dashboardSidebar(
    sidebarMenu(
      menuItem("Visão Geral", tabName = "dashboard", icon = icon("dashboard")),
      menuItem("Previsão de Risco (ML)", tabName = "ml", icon = icon("chart-line")),
      menuItem("Histórico de Alertas", tabName = "history", icon = icon("table"))
    ),
    hr(),
    selectInput("camera_select", "Filtrar Câmera:", 
                choices = c("Todas", "Cam 01", "Cam 02", "Cam 03", "Cam 04"), selected = "Todas")
  ),
  
  dashboardBody(
    tabItems(
      # ABA 1: DASHBOARD TEMPO REAL
      tabItem(tabName = "dashboard",
              fluidRow(
                valueBoxOutput("total_alertas_box", width = 4),
                valueBoxOutput("risco_atual_box", width = 4),
                valueBoxOutput("status_box", width = 4)
              ),
              fluidRow(
                box(title = "Alertas por Hora (Hoje)", status = "primary", solidHeader = TRUE,
                    plotOutput("plot_hourly"), width = 8),
                box(title = "Top Infrações", status = "warning", solidHeader = TRUE,
                    plotOutput("plot_types"), width = 4)
              )
      ),
      
      # ABA 2: MACHINE LEARNING
      tabItem(tabName = "ml",
              h3("🤖 Previsão de Risco (Machine Learning)"),
              p("Este modelo analisa o histórico para prever a probabilidade de acidentes nas próximas horas."),
              fluidRow(
                box(title = "Curva de Risco Previsto (Próximo Turno)", status = "danger", solidHeader = TRUE, width = 12,
                    plotOutput("ml_risk_plot"))
              )
      ),
      
      # ABA 3: TABELA DE DADOS
      tabItem(tabName = "history",
              h3("📋 Registro Completo de Incidentes"),
              dataTableOutput("alert_table")
      )
    )
  )
)

# --- SERVER (LÓGICA) ---
server <- function(input, output, session) {
  
  # Função para conectar e ler dados (Reativa)
  get_data <- reactive({
    invalidateLater(5000, session) # Atualiza a cada 5 segundos (simula tempo real)
    
    con <- dbConnect(RSQLite::SQLite(), db_path)
    
    # Ler alertas
    alertas <- dbGetQuery(con, "
      SELECT a.*, c.nome as camera_nome 
      FROM alertas a 
      JOIN registros r ON a.registro_id = r.registro_id
      JOIN cameras c ON r.camera_id = c.camera_id
    ")
    
    # Ler previsões ML
    previsoes <- dbGetQuery(con, "
      SELECT p.*, c.nome as camera_nome
      FROM previsoes_risco p
      JOIN cameras c ON p.camera_id = c.camera_id
    ")
    
    dbDisconnect(con)
    
    list(alertas = alertas, previsoes = previsoes)
  })
  
  # Filtro de dados baseado na seleção do usuário
  filtered_data <- reactive({
    data <- get_data()$alertas
    if (input$camera_select != "Todas") {
      # Filtro simples por string (adaptar conforme nomes reais no DB)
      data <- data %>% filter(grepl(input$camera_select, camera_nome))
    }
    data
  })
  
  # --- OUTPUTS ABA 1 ---
  
  output$total_alertas_box <- renderValueBox({
    count <- nrow(filtered_data())
    valueBox(count, "Total de Incidentes", icon = icon("exclamation-triangle"), color = "red")
  })
  
  output$risco_atual_box <- renderValueBox({
    # Pega o risco médio da hora atual das previsões
    hora_atual <- as.numeric(format(Sys.time(), "%H"))
    preds <- get_data()$previsoes %>% filter(hora_do_dia == hora_atual)
    
    # Se não tiver dados, assume 0
    if(nrow(preds) == 0) {
      risco <- 0
    } else {
      risco <- round(mean(preds$probabilidade_risco, na.rm = TRUE), 1)
    }
    
    # Proteção extra caso o cálculo dê NaN
    if (is.na(risco)) risco <- 0
    
    cor <- if(risco > 50) "red" else if(risco > 20) "yellow" else "green"
    valueBox(paste0(risco, "%"), "Probabilidade de Risco Agora", icon = icon("bolt"), color = cor)
  })
  
  output$status_box <- renderValueBox({
    valueBox("Operante", "Status do Sistema", icon = icon("server"), color = "green")
  })
  
  output$plot_hourly <- renderPlot({
    df <- filtered_data()
    df$hora <- format(as.POSIXct(df$timestamp), "%H")
    
    ggplot(df, aes(x = hora)) +
      geom_bar(fill = "steelblue") +
      theme_minimal() +
      labs(x = "Hora do Dia", y = "Qtd. Alertas")
  })
  
  output$plot_types <- renderPlot({
    df <- filtered_data()
    ggplot(df, aes(x = tipo)) +
      geom_bar(fill = "orange") +
      theme_minimal() +
      coord_flip() +
      labs(x = "", y = "")
  })
  
  # --- OUTPUTS ABA 2 (ML) ---
  
  output$ml_risk_plot <- renderPlot({
    preds <- get_data()$previsoes
    
    if (input$camera_select != "Todas") {
      preds <- preds %>% filter(grepl(input$camera_select, camera_nome))
    }
    
    ggplot(preds, aes(x = hora_do_dia, y = probabilidade_risco, color = camera_nome)) +
      geom_line(size = 1.2) +
      geom_point(size = 3) +
      theme_minimal() +
      labs(x = "Hora Futura (Turno)", y = "Risco Previsto (Score)", color = "Câmera") +
      theme(legend.position = "bottom")
  })
  
  # --- OUTPUTS ABA 3 ---
  output$alert_table <- renderDataTable({
    filtered_data() %>% 
      select(timestamp, camera_nome, tipo, mensagem) %>%
      arrange(desc(timestamp))
  }, options = list(pageLength = 10))
}

shinyApp(ui, server)