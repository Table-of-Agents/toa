-- +goose Up
-- GitHub 사용자 이름은 바뀔 수 있으므로 바뀌지 않는 사용자 번호로 구분한다.
CREATE TABLE members (
    id         BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    github_id  BIGINT NOT NULL UNIQUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- +goose Down
DROP TABLE members;
