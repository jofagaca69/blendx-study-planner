import { Alert, Badge, Table, Text, Title } from "@mantine/core";
import { IconAlertTriangle } from "@tabler/icons-react";
import type { PlanRebalanceResponse } from "../../api/client";

interface Props {
    rebalance: PlanRebalanceResponse;
}

export default function RebalancePanel({ rebalance }: Props) {
    if (rebalance.status !== "overloaded" || !rebalance.suggestions) return null;

    const { suggestions, total_pending_hours, hours_per_week, weeks_needed } = rebalance;

    return (
        <div style={{ marginTop: "1.5rem" }}>
            <Alert
                icon={<IconAlertTriangle size={16} />}
                color="orange"
                title="Plan overloaded"
                mb="md"
            >
                You have <strong>{total_pending_hours}h</strong> of pending tasks but
                only <strong>{hours_per_week}h/week</strong> available.
                At this pace you need <strong>{weeks_needed} weeks</strong>.
                {" "}Consider reducing task hours or spreading them across more weeks.
            </Alert>

            <Title order={5} mb="sm">
                Option A — Reduce hours per task
            </Title>
            <Table striped highlightOnHover mb="lg">
                <Table.Thead>
                    <Table.Tr>
                        <Table.Th>Task</Table.Th>
                        <Table.Th>Current hours</Table.Th>
                        <Table.Th>Suggested hours</Table.Th>
                    </Table.Tr>
                </Table.Thead>
                <Table.Tbody>
                    {suggestions.reduce_per_task.map((s) => (
                        <Table.Tr key={s.task_id}>
                            <Table.Td>{s.title}</Table.Td>
                            <Table.Td>{s.current_hours}h</Table.Td>
                            <Table.Td>
                                <Badge color="orange" variant="light">
                                    {s.suggested_hours}h
                                </Badge>
                            </Table.Td>
                        </Table.Tr>
                    ))}
                </Table.Tbody>
            </Table>

            <Title order={5} mb="xs">
                Option B — Spread over more weeks
            </Title>
            <Text size="sm" c="dimmed">
                Keep task hours as-is and plan for{" "}
                <strong>{suggestions.spread_over_weeks.weeks_needed} weeks</strong> of{" "}
                <strong>{suggestions.spread_over_weeks.hours_per_week}h/week</strong>.
                You have <strong>{suggestions.spread_over_weeks.excess_hours}h</strong> in excess of your weekly budget.
            </Text>
        </div>
    );
}