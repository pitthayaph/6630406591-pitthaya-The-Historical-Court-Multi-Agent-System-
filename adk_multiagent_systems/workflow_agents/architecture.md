```mermaid
graph TD
    subgraph "User Interaction"
        User_Input[User provides a topic]
    end

    subgraph "Root Agent: inquiry_agent"
        A[inquiry_agent]
    end

    subgraph "Sequential Agent: historical_court_system"
        B(historical_court_system)
    end

    subgraph "Loop Agent: trial_review_loop (max 3 iterations)"
        C{{trial_review_loop}}
    end

    subgraph "Parallel Agent: investigation_team"
        D((investigation_team))
    end

    subgraph "Investigator Agents"
        E[admirer]
        F[critic_investigator]
    end

    subgraph "Evaluation Agent"
        G[judge]
    end

    subgraph "Reporting Agent"
        H[verdict_agent]
    end

    subgraph "Tools"
        T1[append_to_state]
        T2[LangchainTool: Wikipedia]
        T3[exit_loop]
        T4[write_file]
    end

    User_Input --> A
    A -- Uses --> T1
    A -- Transfers to --> B

    B --> C
    C -- 1. Runs --> D
    D -- Runs in Parallel --> E & F
    E -- Uses --> T2 & T1
    F -- Uses --> T2 & T1
    C -- 2. Runs --> G
    G -- Uses --> T3
    C -- Loop until judge calls exit_loop or max_iterations --> C
    B -- 2. After loop --> H
    H -- Uses --> T4
```